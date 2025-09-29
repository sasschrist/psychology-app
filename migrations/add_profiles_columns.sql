alter table profiles
add column if not exists full_name text,
add column if not exists avatar_url text,
add column if not exists phone text,
add column if not exists role text,
add column if not exists created_at timestamptz default now(),
add column if not exists updated_at timestamptz;
