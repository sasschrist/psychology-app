from .db import get_supabase

def ensure_profiles_status_column():
    sb = get_supabase()
    try:
        # Try selecting from profiles to see if column exists
        res = sb.table("profiles").select("status").limit(1).execute()
        return  # If no error, status column exists
    except Exception:
        pass

    # Fallback: attempt to run raw SQL via RPC (if function exists in Supabase)
    try:
        sb.rpc("exec_sql", {
            "query": "ALTER TABLE profiles ADD COLUMN IF NOT EXISTS status TEXT DEFAULT 'active';"
        }).execute()
    except Exception as e:
        print(f"[WARN] Could not auto-migrate profiles.status: {e}")
