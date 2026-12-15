// PAIN – Strava connection. One Supabase Edge Function, named "strava".
//   GET  ?connect=<athlete code>  -> sends the athlete to Strava to approve access
//   GET  ?code=…&state=…          -> Strava sends him back here; tokens are saved
//   POST {code}                    -> pulls his recent runs from Strava and returns them
//   POST {code, action:"disconnect"} -> revokes access and deletes his Strava data
// Secrets (Supabase > Edge Functions > Secrets): STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET.
// Turn OFF "Verify JWT" for this function: Strava's redirect carries no Supabase login.
import { createClient } from 'npm:@supabase/supabase-js@2';

const SB_URL = Deno.env.get('SUPABASE_URL')!;
const SB_KEY = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? Deno.env.get('SUPABASE_SECRET_KEY')!;
const CID = Deno.env.get('STRAVA_CLIENT_ID') ?? '';
const CSECRET = Deno.env.get('STRAVA_CLIENT_SECRET') ?? '';
const APP = Deno.env.get('APP_URL') ?? 'https://journeyelectric.github.io/training/';
const SELF = SB_URL + '/functions/v1/strava';
const RUNS = new Set(['Run', 'TrailRun', 'VirtualRun']);

const db = createClient(SB_URL, SB_KEY, { auth: { persistSession: false } });
const cors = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
};
const json = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...cors, 'Content-Type': 'application/json' } });
const text = (t: string, status = 200) => new Response(t, { status, headers: { 'Content-Type': 'text/plain; charset=utf-8' } });

async function athleteByCode(code: unknown) {
  if (typeof code !== 'string' || !code || code.length > 64) return null;
  const { data } = await db.from('athletes').select('id, code').eq('code', code).maybeSingle();
  return data;
}

async function stravaToken(athleteId: string) {
  const { data: t } = await db.from('strava_tokens').select('*').eq('athlete_id', athleteId).maybeSingle();
  if (!t) return null;
  if (t.expires_at > Date.now() / 1000 + 120) return t;
  const r = await fetch('https://www.strava.com/oauth/token', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ client_id: CID, client_secret: CSECRET, grant_type: 'refresh_token', refresh_token: t.refresh_token }),
  });
  if (!r.ok) return null;
  const j = await r.json();
  const fresh = { access_token: j.access_token, refresh_token: j.refresh_token, expires_at: j.expires_at, updated_at: new Date().toISOString() };
  await db.from('strava_tokens').update(fresh).eq('athlete_id', athleteId);
  return { ...t, ...fresh };
}

async function recentRuns(athleteId: string) {
  const since = new Date(Date.now() - 45 * 864e5).toISOString().slice(0, 19);
  const { data } = await db.from('strava_activities')
    .select('id, name, sport_type, start_local, distance_m, moving_s, elapsed_s')
    .eq('athlete_id', athleteId).gte('start_local', since).order('start_local');
  return data ?? [];
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response('ok', { headers: cors });
  const u = new URL(req.url);

  if (req.method === 'GET') {
    if (!CID || !CSECRET) return text('Strava is not set up yet: add STRAVA_CLIENT_ID and STRAVA_CLIENT_SECRET in Supabase Edge Function secrets.', 500);
    const connect = u.searchParams.get('connect');
    if (connect) {
      if (!(await athleteByCode(connect))) return text('This link is not valid.', 404);
      const q = new URLSearchParams({ client_id: CID, redirect_uri: SELF, response_type: 'code', approval_prompt: 'auto', scope: 'read,activity:read_all', state: connect });
      return Response.redirect('https://www.strava.com/oauth/authorize?' + q, 302);
    }
    const state = u.searchParams.get('state') ?? '';
    const a = await athleteByCode(state);
    if (!a) return text('This link is not valid.', 404);
    const back = (result: string) => Response.redirect(APP + '?k=' + encodeURIComponent(state) + '&strava=' + result, 302);
    const code = u.searchParams.get('code');
    if (u.searchParams.get('error') || !code) return back('denied');
    const r = await fetch('https://www.strava.com/oauth/token', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ client_id: CID, client_secret: CSECRET, code, grant_type: 'authorization_code' }),
    });
    if (!r.ok) return back('error');
    const j = await r.json();
    const { error } = await db.from('strava_tokens').upsert({
      athlete_id: a.id, strava_athlete_id: j.athlete?.id ?? null, access_token: j.access_token, refresh_token: j.refresh_token,
      expires_at: j.expires_at, scope: u.searchParams.get('scope') ?? '', updated_at: new Date().toISOString(),
    });
    return back(error ? 'error' : 'connected');
  }

  if (req.method === 'POST') {
    let body: Record<string, unknown> = {};
    try { body = await req.json(); } catch { /* empty body */ }
    const a = await athleteByCode(body.code);
    if (!a) return json({ error: 'unknown link' }, 404);

    if (body.action === 'disconnect') {
      const t = await stravaToken(a.id);
      if (t) await fetch('https://www.strava.com/oauth/deauthorize', { method: 'POST', headers: { Authorization: 'Bearer ' + t.access_token } }).catch(() => {});
      await db.from('strava_tokens').delete().eq('athlete_id', a.id);
      await db.from('strava_activities').delete().eq('athlete_id', a.id);
      return json({ connected: false, activities: [] });
    }

    const t = await stravaToken(a.id);
    if (!t) return json({ connected: false, activities: [] });
    const after = Math.floor(Date.now() / 1000) - 21 * 86400;
    const r = await fetch(`https://www.strava.com/api/v3/athlete/activities?after=${after}&per_page=100`, { headers: { Authorization: 'Bearer ' + t.access_token } });
    if (r.ok) {
      const list = await r.json();
      const rows = (Array.isArray(list) ? list : [])
        .filter((x) => RUNS.has(x.sport_type) || x.type === 'Run')
        .map((x) => ({
          id: x.id, athlete_id: a.id, name: String(x.name ?? '').slice(0, 200), sport_type: x.sport_type ?? x.type,
          start_local: String(x.start_date_local).replace('Z', '').slice(0, 19),
          distance_m: x.distance, moving_s: x.moving_time, elapsed_s: x.elapsed_time,
        }));
      if (rows.length) await db.from('strava_activities').upsert(rows);
    }
    return json({ connected: true, synced: r.ok, activities: await recentRuns(a.id) });
  }

  return json({ error: 'method not allowed' }, 405);
});
