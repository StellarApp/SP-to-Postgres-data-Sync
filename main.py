import os
import argparse
from typing import Callable, Dict, Any, List
from dotenv import load_dotenv

from graph_client import get_token, get_site_id, fetch_list_items
from db import upsert_many

from jobs import organizations, buildings

load_dotenv()

JOBS = {
    "organizations": organizations,
    "buildings": buildings,
}

def run_job(job_name: str, limit: int = 0, dry_run: bool = False) -> None:
    if job_name not in JOBS:
        raise SystemExit(f"Unknown job: {job_name}. Choose from: {', '.join(JOBS.keys())}")

    job = JOBS[job_name]

    token = get_token()
    site_id = get_site_id(token)

    # list id per job from env
    list_id_env = f"SP_LIST_ID_{job_name.upper()}"
    list_id = os.getenv(list_id_env)
    if not list_id:
        raise SystemExit(f"Missing env var: {list_id_env}")

    items = fetch_list_items(site_id, list_id, token, limit=limit)
    print(f"[{job_name}] fetched items: {len(items)}")


    rows = [job.map_item(it) for it in items]
    good = [r for r in rows if job.is_valid(r)]
    bad = len(rows) - len(good)

    print(f"[{job_name}] ready: {len(good)} | skipped: {bad}")
    if good[:2]:
        print(f"[{job_name}] sample row:", good[0])

    if dry_run:
        print(f"[{job_name}] dry-run: no DB writes.")
        return

    values = [job.to_values(r) for r in good]
    written = upsert_many(job.UPSERT_SQL, values)
    print(f"[{job_name}] upserted rows: {written}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", choices=list(JOBS.keys()), required=True)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    run_job(args.job, limit=args.limit, dry_run=args.dry_run)

if __name__ == "__main__":
    main()
