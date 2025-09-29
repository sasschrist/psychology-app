-- Function to auto-create a profile when a new user signs up
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
as $$
begin
  insert into public.profiles (id, email, full_name, role, status, created_at)
  values (
    new.id,
    new.email,
    coalesce(new.raw_user_meta_data->>'full_name', ''),
    'patient',
    'active',
    now()
  )
  on conflict (id) do nothing;
  return new;
end;
$$;

-- Trigger: whenever a new user is added to auth.users, call the function
drop trigger if exists on_auth_user_created on auth.users;

create trigger on_auth_user_created
after insert on auth.users
for each row execute procedure public.handle_new_user();

-- Backfill existing users who don’t yet have profiles
insert into public.profiles (id, email, full_name, role, status, created_at)
select 
  u.id,
  u.email,
  coalesce(u.raw_user_meta_data->>'full_name', ''),
  'patient',
  'active',
  now()
from auth.users u
left join public.profiles p on p.id = u.id
where p.id is null;
