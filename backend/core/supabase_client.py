from supabase import Client, create_client

from core.config import SUPABASE_PUBLISHABLE_KEY, SUPABASE_URL


def get_supabase() -> Client:
    return create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)


def get_user_supabase(token: str) -> Client:
    supabase = get_supabase()
    supabase.postgrest.auth(token)
    return supabase