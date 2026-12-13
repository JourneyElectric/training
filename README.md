# PAIN

GET JACKED OR DIE.

A small coaching app: the coach plans workouts (with exercise videos), the athlete opens a private link on his phone, logs each set and leaves notes.

- `index.html` – the whole app
- `config.js` – Supabase project URL and anon key
- `supabase/schema.sql` – tables, security rules, athlete functions and video storage (run once in the Supabase SQL Editor)
- `manifest.webmanifest`, `icons/` – home-screen icon

Coach: open the site with `?coach` and sign in. Athlete: the link shown in the Coach tab (`?k=…`). No athlete account needed.
