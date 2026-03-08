import os
from typing import List, Tuple, Any
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

load_dotenv()

PG_DSN = (
    f"host={os.getenv('PGHOST')} "
    f"port={os.getenv('PGPORT', '5432')} "
    f"dbname={os.getenv('PGDATABASE')} "
    f"user={os.getenv('PGUSER')} "
    f"password={os.getenv('PGPASSWORD')}"
)

def require_db_env():
    for k in ["PGHOST", "PGDATABASE", "PGUSER", "PGPASSWORD"]:
        if not os.getenv(k):
            raise RuntimeError(f"Missing env var: {k}")

def upsert_many(sql: str, values: List[Tuple[Any, ...]], page_size: int = 500) -> int:
    require_db_env()
    if not values:
        return 0

    with psycopg2.connect(PG_DSN) as conn:
        with conn.cursor() as cur:
            execute_values(cur, sql, values, page_size=page_size)
        conn.commit()
    return len(values)
