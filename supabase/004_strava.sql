-- Update 4: Strava. Paste into Supabase > SQL Editor > New query, then Run. Safe to run more than once.

-- Strava login tokens. No policies and no grants: only the server function (service role) can read them.
create table if not exists public.strava_tokens (
  athlete_id uuid primary key references public.athletes(id) on delete cascade,
  strava_athlete_id bigint,
  access_token text not null,
  refresh_token text not null,
  expires_at bigint not null,
  scope text not null default '',
  updated_at timestamptz not null default now()
);
alter table public.strava_tokens enable row level security;
revoke all on public.strava_tokens from anon, authenticated;

-- His runs as Strava reports them.
create table if not exists public.strava_activities (
  id bigint primary key,
  athlete_id uuid not null references public.athletes(id) on delete cascade,
  name text not null default '',
  sport_type text not null default '',
  start_local timestamp not null,
  distance_m real not null default 0,
  moving_s int not null default 0,
  elapsed_s int not null default 0
);
create index if not exists strava_activities_athlete on public.strava_activities (athlete_id, start_local);
alter table public.strava_activities enable row level security;
revoke all on public.strava_activities from anon;
grant select on public.strava_activities to authenticated;
drop policy if exists coach_strava on public.strava_activities;
create policy coach_strava on public.strava_activities for select to authenticated
  using (exists (select 1 from public.athletes a where a.id = athlete_id and a.coach_id = auth.uid()));

-- The server function runs as service_role; give it what it needs.
grant select on public.athletes to service_role;
grant all on public.strava_tokens, public.strava_activities to service_role;

-- Athlete read: now also says whether Strava is connected and returns his recent Strava runs.
create or replace function public.athlete_get(p_code text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a public.athletes;
begin
  select * into a from public.athletes where code = p_code;
  if a.id is null then raise exception 'unknown code'; end if;
  return jsonb_build_object(
    'athlete', jsonb_build_object('name', a.name, 'units', a.units, 'dist_units', a.dist_units),
    'workouts', coalesce((select jsonb_agg(to_jsonb(w) - 'athlete_id') from public.workouts w where w.athlete_id = a.id), '[]'::jsonb),
    'logs', coalesce((select jsonb_agg(jsonb_build_object('workout_id', l.workout_id, 'data', l.data)) from public.logs l where l.athlete_id = a.id), '[]'::jsonb),
    'strava', jsonb_build_object(
      'connected', exists (select 1 from public.strava_tokens t where t.athlete_id = a.id),
      'activities', coalesce((select jsonb_agg(to_jsonb(s) - 'athlete_id' order by s.start_local) from public.strava_activities s
                              where s.athlete_id = a.id and s.start_local > now() - interval '45 days'), '[]'::jsonb))
  );
end $$;
