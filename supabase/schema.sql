-- Run this once in Supabase: Dashboard > SQL Editor > New query > paste > Run.

create table if not exists public.solves (
  id           bigint generated always as identity primary key,
  player       text        not null,                 -- name as the player typed it
  player_key   text        not null,                 -- lowercase, used to tell players apart
  challenge_id text        not null,
  solved_at    timestamptz not null default now(),
  unique (player_key, challenge_id)                  -- one solve per player per challenge
);

create index if not exists solves_solved_at_idx on public.solves (solved_at);

-- Lock the table. Nobody can read or write it with the public (publishable) key.
-- Only the server functions in /api can, using the secret key.
alter table public.solves enable row level security;
