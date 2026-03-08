import os
from typing import Any, Dict, Tuple, Optional

JOB_NAME = "buildings"
DEFAULT_TIMEZONE = os.getenv("DEFAULT_TIMEZONE", "America/New_York")

def to_float(x: Any) -> Optional[float]:
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace(",", "").replace("$", "").strip()
    try:
        return float(s)
    except ValueError:
        return None

def to_int(x: Any) -> Optional[int]:
    if x is None or x == "":
        return None
    try:
        return int(str(x).strip())
    except ValueError:
        return None

def extract_address(f: Dict[str, Any]) -> Optional[str]:
    # Buildings list has a complex 'Location' object; displayName is best single-line.
    loc = f.get("Location")
    if isinstance(loc, dict):
        if loc.get("displayName"):
            return str(loc["displayName"]).strip()
        addr = loc.get("address")
        if isinstance(addr, dict):
            parts = [addr.get("street"), addr.get("city"), addr.get("state"), addr.get("postalCode")]
            parts = [str(p).strip() for p in parts if p]
            return ", ".join(parts) if parts else None
    # fallback
    a = f.get("Address")
    return a.strip() if isinstance(a, str) else a

def normalize_name(name: Any) -> str:
    if not isinstance(name, str):
        return ""
    return " ".join(name.split()).strip()

def map_item(item: Dict[str, Any]) -> Dict[str, Any]:
    f = item.get("fields") or {}
    return {
        "name": normalize_name(f.get("Title")),
        "address": extract_address(f),
        "gross_sqft": to_float(f.get("SquareFeet")),  # from your keys list
        "timezone": DEFAULT_TIMEZONE,
        "customer_group_lookup_id": to_int(f.get("CustomerGroupLookupId")),
    }

def is_valid(row: Dict[str, Any]) -> bool:
    # only require name; customer_group_lookup_id can be NULL
    return bool(row.get("name"))

# Title should be unique
UPSERT_SQL = """
insert into public.buildings (name, address, gross_sqft, timezone, customer_group_lookup_id)
values %s
on conflict (name)
do update set
  address = excluded.address,
  gross_sqft = excluded.gross_sqft,
  timezone = excluded.timezone,
  customer_group_lookup_id = excluded.customer_group_lookup_id;
"""

def to_values(row: Dict[str, Any]) -> Tuple[Any, ...]:
    return (
        row["name"],
        row.get("address"),
        row.get("gross_sqft"),
        row.get("timezone"),
        row.get("customer_group_lookup_id"),
    )
