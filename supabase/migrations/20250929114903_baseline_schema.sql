-- Baseline schema for profiles
create table if not exists profiles (
    id uuid primary key,
    email text not null,
    status text default 'active',
    created_at timestamptz default now(),
    full_name text,
    avatar_url text,
    phone text,
    role text default 'patient'
);

-- Baseline schema for sessions
-- (Note: if this collides with Supabase's own auth.sessions table, rename it "therapy_sessions")
create table if not exists sessions (
    id uuid primary key default gen_random_uuid(),
    user_id uuid references profiles (id),
    title text not null,
    start_at timestamptz not null,
    duration_mins int not null default 50,
    notes text,
    room text,
    created_at timestamptz default now(),
    updated_at timestamptz
);
