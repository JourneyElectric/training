# Generates 003_two_week_plan.sql from the coach's two-week schedule.
import json
L = lambda n, s, r, notes='': {'name': n, 'sets': s, 'reps': r, 'weight': '', 'rest': '', 'notes': notes, 'link': ''}
RUN = lambda n, t, notes: {'kind': 'run', 'name': n, 'reps': '1', 'dist': '', 'time': t, 'pace': '', 'rest': '', 'notes': notes, 'link': ''}
LIFT_NOTE = 'Lift before running. Leave about 3 reps in reserve.'
T = {
 'home': ('Home strength', 'Home workout, 25–35 min. Leave about 3 reps in reserve.', [
   L('Goblet squat', '2', '12'), L('Dumbbell bench press', '2', '10'), L('Dumbbell row', '2', '10'),
   L('Dumbbell Romanian deadlift', '2', '10'), L('EZ-bar biceps curls', '2', '12'), L('Plank', '2', '30 sec')]),
 'full': ('Full-body strength', 'Gym, 30–35 min. Leave about 3 reps in reserve.', [
   L('Leg press', '3', '10'), L('Machine chest press', '3', '10'), L('Seated cable row', '3', '10'),
   L('Seated leg curl', '2', '12'), L('Adductor machine', '2', '12'), L('Plank', '2', '30 sec')]),
 'lower': ('Lower body + core', 'Gym, 25–30 min. Leave about 3 reps in reserve.', [
   L('Goblet squat', '3', '10'), L('Hip thrust', '3', '10'), L('Leg extension', '2', '12'),
   L('Abductor machine', '2', '12'), L('Standing calf raises', '2', '15'), L('Cable crunch', '2', '12')]),
 'upper': ('Upper body + treadmill', 'Gym, 20 min lifting + 20 min treadmill. ' + LIFT_NOTE, [
   L('Chest press', '2', '10'), L('Lat pulldown', '2', '10'), L('Biceps curls', '2', '12'), L('Triceps pushdowns', '2', '12'),
   RUN('Treadmill run', '20:00', 'Conversational pace')]),
 'core': ('Core, hips + treadmill', 'Gym, 15 min lifting + 20 min treadmill. ' + LIFT_NOTE, [
   L('Adductor machine', '2', '12'), L('Abductor machine', '2', '12'), L('Dead bugs', '2', '8/side'), L('Side plank', '2', '20 sec/side'),
   RUN('Treadmill run', '20:00', 'Conversational pace')]),
 'run': ('Easy run', 'Keep it conversational.', [RUN('Easy run', '25–30 min', 'Conversational pace. You should be able to talk.')]),
}
# (day offset from Week 1 Monday, template, where he wakes up, extra note)
PLAN = [
 (0, 'home', "Mom's", ''), (1, 'run', "Mom's", ''), (3, 'full', "Dad's", ''),
 (4, 'core', "Dad's", 'Heading to Mom\'s after.'), (5, 'home', "Mom's", ''), (6, 'run', "Mom's", 'Heading to Dad\'s after.'),
 (7, 'lower', "Dad's", 'Several gym mornings in a row this week: keep the shorter sessions light.'),
 (8, 'upper', "Dad's", ''), (9, 'core', "Dad's", 'Heading to Mom\'s after.'), (11, 'run', "Mom's", 'Heading to Dad\'s after.'),
 (12, 'full', "Dad's", ''),
 (13, 'upper', "Dad's", 'If you are tired, make this a treadmill-only or recovery morning. Heading to Mom\'s after.'),
]
def q(s): return "'" + s.replace("'", "''") + "'"
vals = []
for off, key, where, extra in PLAN:
    title, note, ex = T[key]
    notes = f'At {where}. {note}' + (f' {extra}' if extra else '') + ' Big breakfast after training.'
    vals.append(f"  ({q(f'plan-d{off:02d}')}, {off}, {q(title)}, {q(notes)}, {q(json.dumps(ex, ensure_ascii=False))}::jsonb)")
sql = f"""-- Update 3: the two-week plan. Run after update 2. Safe to run again (it overwrites these 12 workouts).
-- Week 1 starts on the Monday below: change this one date to move the whole plan.
with start as (select date '2026-12-21' as d),
a as (select id from public.athletes order by created_at limit 1),
plan(id, day, title, notes, exercises) as (values
{',\n'.join(vals)}
)
insert into public.workouts (id, athlete_id, title, date, notes, exercises, sample, ord, added_by, updated_at)
select p.id, a.id, p.title, start.d + p.day, p.notes, p.exercises, false, 0, 'coach', now()
from plan p, a, start
on conflict (id) do update
  set title = excluded.title, date = excluded.date, notes = excluded.notes, exercises = excluded.exercises, moved_from = null, updated_at = now();

-- Remove the three placeholder "Starter" workouts the app created on first sign-in.
delete from public.workouts where sample = true;
"""
open('supabase/003_two_week_plan.sql', 'w').write(sql)
print(len(PLAN), 'workouts')
