create table if not exists public.solves (
  id           bigint generated always as identity primary key,
  player       text        not null,                 -- name as the player typed it
  player_key   text        not null,                 -- lowercase, used to tell players apart
  challenge_id text        not null,
  solved_at    timestamptz not null default now(),
  unique (player_key, challenge_id)                  -- one solve per player per challenge
);

create index if not exists solves_solved_at_idx on public.solves (solved_at);

alter table public.solves enable row level security;
