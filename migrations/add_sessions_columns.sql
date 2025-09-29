alter table sessions
add column if not exists title text,
add column if not exists date date,
add column if not exists start_time time,
add column if not exists duration integer,
add column if not exists notes text,
add column if not exists user_id uuid,
add column if not exists therapist_id uuid,
add column if not exists created_at timestamptz default now();
