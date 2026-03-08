import os
import requests
from typing import Any, Dict, List
from dotenv import load_dotenv

load_dotenv()

GRAPH_BASE = "https://graph.microsoft.com/v1.0"

TENANT_ID = os.getenv("TENANT_ID")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
SP_HOSTNAME = os.getenv("SP_HOSTNAME")
SP_SITE_PATH = os.getenv("SP_SITE_PATH")

def require_env(name: str) -> str:
    v = os.getenv(name)
    if not v:
        raise RuntimeError(f"Missing env var: {name}")
    return v

def get_token() -> str:
    require_env("TENANT_ID"); require_env("CLIENT_ID"); require_env("CLIENT_SECRET")
    url = f"https://login.microsoftonline.com/{TENANT_ID}/oauth2/v2.0/token"
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials",
        "scope": "https://graph.microsoft.com/.default",
    }
    r = requests.post(url, data=data, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]

def graph_get(url: str, token: str) -> Dict[str, Any]:
    r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=60)
    r.raise_for_status()
    return r.json()

def get_site_id(token: str) -> str:
    require_env("SP_HOSTNAME"); require_env("SP_SITE_PATH")
    url = f"{GRAPH_BASE}/sites/{SP_HOSTNAME}:{SP_SITE_PATH}"
    return graph_get(url, token)["id"]

def fetch_list_items(site_id: str, list_id: str, token: str, limit: int = 0) -> List[Dict[str, Any]]:
    url = f"{GRAPH_BASE}/sites/{site_id}/lists/{list_id}/items?$expand=fields"
    items: List[Dict[str, Any]] = []

    while True:
        data = graph_get(url, token)
        items.extend(data.get("value", []))

        if limit and len(items) >= limit:
            return items[:limit]

        next_link = data.get("@odata.nextLink")
        if not next_link:
            break
        url = next_link

    return items
