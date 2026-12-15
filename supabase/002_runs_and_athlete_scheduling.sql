-- Update 2: runs (distance units) and letting the athlete add and reschedule workouts.
-- Paste into Supabase > SQL Editor > New query, then Run. Safe to run more than once.

alter table public.athletes add column if not exists dist_units text not null default 'km';
alter table public.workouts add column if not exists added_by text not null default 'coach';
alter table public.workouts add column if not exists moved_from date;

-- Athlete read: now includes distance units (workouts already return every column).
create or replace function public.athlete_get(p_code text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare a public.athletes;
begin
  select * into a from public.athletes where code = p_code;
  if a.id is null then raise exception 'unknown code'; end if;
  return jsonb_build_object(
    'athlete', jsonb_build_object('name', a.name, 'units', a.units, 'dist_units', a.dist_units),
    'workouts', coalesce((select jsonb_agg(to_jsonb(w) - 'athlete_id') from public.workouts w where w.athlete_id = a.id), '[]'::jsonb),
    'logs', coalesce((select jsonb_agg(jsonb_build_object('workout_id', l.workout_id, 'data', l.data)) from public.logs l where l.athlete_id = a.id), '[]'::jsonb)
  );
end $$;

-- Athlete: move any of his workouts to another day. Remembers the original day.
create or replace function public.athlete_move_workout(p_code text, p_workout text, p_date date)
returns void language plpgsql security definer set search_path = public as $$
declare a_id uuid;
begin
  select id into a_id from public.athletes where code = p_code;
  if a_id is null then raise exception 'not allowed'; end if;
  update public.workouts
     set moved_from = case when coalesce(moved_from, date) = p_date then null else coalesce(moved_from, date) end,
         date = p_date, updated_at = now()
   where id = p_workout and athlete_id = a_id;
  if not found then raise exception 'not allowed'; end if;
end $$;

-- Athlete: add a workout, or edit one he added. He cannot edit the coach's workouts.
create or replace function public.athlete_save_workout(p_code text, p_workout text, p_doc jsonb)
returns void language plpgsql security definer set search_path = public as $$
declare a_id uuid; w public.workouts;
begin
  if octet_length(p_doc::text) > 30000 then raise exception 'too large'; end if;
  if length(p_workout) > 64 then raise exception 'bad id'; end if;
  select id into a_id from public.athletes where code = p_code;
  if a_id is null then raise exception 'not allowed'; end if;
  select * into w from public.workouts where id = p_workout;
  if w.id is not null and (w.athlete_id <> a_id or w.added_by <> 'athlete') then raise exception 'not allowed'; end if;
  insert into public.workouts (id, athlete_id, title, date, notes, exercises, added_by, updated_at)
  values (p_workout, a_id, left(coalesce(p_doc->>'title', ''), 200), (p_doc->>'date')::date,
          left(coalesce(p_doc->>'notes', ''), 2000), coalesce(p_doc->'exercises', '[]'::jsonb), 'athlete', now())
  on conflict (id) do update
    set title = excluded.title, date = excluded.date, notes = excluded.notes, exercises = excluded.exercises, updated_at = now();
end $$;

-- Athlete: delete a workout he added (never the coach's).
create or replace function public.athlete_delete_workout(p_code text, p_workout text)
returns void language plpgsql security definer set search_path = public as $$
declare a_id uuid;
begin
  select id into a_id from public.athletes where code = p_code;
  if a_id is null then raise exception 'not allowed'; end if;
  delete from public.workouts where id = p_workout and athlete_id = a_id and added_by = 'athlete';
end $$;

revoke all on function public.athlete_move_workout(text, text, date) from public;
revoke all on function public.athlete_save_workout(text, text, jsonb) from public;
revoke all on function public.athlete_delete_workout(text, text) from public;
grant execute on function public.athlete_move_workout(text, text, date) to anon, authenticated;
grant execute on function public.athlete_save_workout(text, text, jsonb) to anon, authenticated;
grant execute on function public.athlete_delete_workout(text, text) to anon, authenticated;
