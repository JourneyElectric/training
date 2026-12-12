-- Training app schema. Paste this whole file into Supabase > SQL Editor > New query, then Run.
-- Safe to run more than once.

create table if not exists public.athletes (
  id uuid primary key default gen_random_uuid(),
  coach_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  name text not null default '',
  units text not null default 'lb' check (units in ('lb', 'kg')),
  code text not null unique default substr(replace(gen_random_uuid()::text, '-', ''), 1, 16),
  created_at timestamptz not null default now()
);

create table if not exists public.workouts (
  id text primary key,
  athlete_id uuid not null references public.athletes(id) on delete cascade,
  title text not null default '',
  date date not null,
  notes text not null default '',
  exercises jsonb not null default '[]'::jsonb,
  sample boolean not null default false,
  ord int not null default 0,
  updated_at timestamptz not null default now()
);
create index if not exists workouts_athlete_date on public.workouts (athlete_id, date);

create table if not exists public.logs (
  workout_id text primary key references public.workouts(id) on delete cascade,
  athlete_id uuid not null references public.athletes(id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);

-- Table access for the signed-in coach only (needed when "Grant API access to new tables" is off).
-- The athlete (anon) gets no table access at all: only the two functions below.
grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on public.athletes, public.workouts, public.logs to authenticated;
revoke all on public.athletes, public.workouts, public.logs from anon;

-- Row level security: the coach (signed in) sees only their own athletes' rows.
-- The athlete never touches tables directly; he uses the functions below with his private code.
alter table public.athletes enable row level security;
alter table public.workouts enable row level security;
alter table public.logs enable row level security;

drop policy if exists coach_athletes on public.athletes;
create policy coach_athletes on public.athletes for all to authenticated
  using (coach_id = auth.uid()) with check (coach_id = auth.uid());

drop policy if exists coach_workouts on public.workouts;
create policy coach_workouts on public.workouts for all to authenticated
  using (exists (select 1 from public.athletes a where a.id = athlete_id and a.coach_id = auth.uid()))
  with check (exists (select 1 from public.athletes a where a.id = athlete_id and a.coach_id = auth.uid()));

drop policy if exists coach_logs on public.logs;
create policy coach_logs on public.logs for all to authenticated
  using (exists (select 1 from public.athletes a where a.id = athlete_id and a.coach_id = auth.uid()))
  with check (exists (select 1 from public.athletes a where a.id = athlete_id and a.coach_id = auth.uid()));

-- Athlete: read his plan and logs with his code.
create or replace function public.athlete_get(p_code text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a public.athletes;
begin
  select * into a from public.athletes where code = p_code;
  if a.id is null then raise exception 'unknown code'; end if;
  return jsonb_build_object(
    'athlete', jsonb_build_object('name', a.name, 'units', a.units),
    'workouts', coalesce((select jsonb_agg(to_jsonb(w) - 'athlete_id') from public.workouts w where w.athlete_id = a.id), '[]'::jsonb),
    'logs', coalesce((select jsonb_agg(jsonb_build_object('workout_id', l.workout_id, 'data', l.data)) from public.logs l where l.athlete_id = a.id), '[]'::jsonb)
  );
end $$;

-- Athlete: save his log for one workout. The coach's reply is kept, never overwritten by the athlete.
create or replace function public.athlete_save_log(p_code text, p_workout text, p_data jsonb)
returns void language plpgsql security definer set search_path = public as $$
declare a_id uuid; note text;
begin
  if octet_length(p_data::text) > 20000 then raise exception 'too large'; end if;
  select a.id into a_id from public.athletes a join public.workouts w on w.athlete_id = a.id
    where a.code = p_code and w.id = p_workout;
  if a_id is null then raise exception 'not allowed'; end if;
  select data->>'coachNote' into note from public.logs where workout_id = p_workout;
  insert into public.logs (workout_id, athlete_id, data, updated_at)
    values (p_workout, a_id, p_data || jsonb_build_object('coachNote', coalesce(note, '')), now())
  on conflict (workout_id) do update
    set data = excluded.data, updated_at = now();
end $$;

-- Coach: set only the reply on a log, leaving the athlete's entries alone.
create or replace function public.coach_set_note(p_workout text, p_note text)
returns void language plpgsql security invoker set search_path = public as $$
declare a_id uuid;
begin
  select athlete_id into a_id from public.workouts where id = p_workout;
  if a_id is null then raise exception 'not allowed'; end if;
  insert into public.logs (workout_id, athlete_id, data)
    values (p_workout, a_id, jsonb_build_object('coachNote', p_note))
  on conflict (workout_id) do update
    set data = public.logs.data || jsonb_build_object('coachNote', p_note), updated_at = now();
end $$;

revoke all on function public.athlete_get(text) from public;
revoke all on function public.athlete_save_log(text, text, jsonb) from public;
grant execute on function public.athlete_get(text) to anon, authenticated;
grant execute on function public.athlete_save_log(text, text, jsonb) to anon, authenticated;
grant execute on function public.coach_set_note(text, text) to authenticated;

-- Exercise videos and photos. Public bucket: files have random names and are only linked from the app.
-- 50 MB per file is the Supabase free-plan limit.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('media', 'media', true, 52428800, array['image/*', 'video/*'])
on conflict (id) do update set public = true, file_size_limit = 52428800, allowed_mime_types = array['image/*', 'video/*'];

drop policy if exists coach_media_insert on storage.objects;
create policy coach_media_insert on storage.objects for insert to authenticated
  with check (bucket_id = 'media' and (storage.foldername(name))[1] = auth.uid()::text);

drop policy if exists coach_media_delete on storage.objects;
create policy coach_media_delete on storage.objects for delete to authenticated
  using (bucket_id = 'media' and (storage.foldername(name))[1] = auth.uid()::text);
