import os
from dotenv import load_dotenv
from supabase import create_client

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = (
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    or os.getenv("SUPABASE_ANON_KEY")
)

supabase = None

if (
    SUPABASE_URL
    and SUPABASE_KEY
    and SUPABASE_URL.startswith(("https://", "http://"))
    and not SUPABASE_URL.startswith("https://your_")
):
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def get_supabase():
    if supabase is None:
        raise RuntimeError(
            "Supabase is not configured. "
            "Add valid Supabase credentials to backend/.env"
        )

    return supabase