from typing import Any, Dict, Tuple, Optional

JOB_NAME = "organizations"

def to_int(x: Any) -> Optional[int]:
    if x is None:
        return None
    try:
        return int(str(x).strip())
    except (ValueError, TypeError):
        return None

def map_item(item: Dict[str, Any]) -> Dict[str, Any]:
    f = item.get("fields") or {}
    

    return {
        "name": (f.get("Title") or "").strip(),
        "customer_group_lookup_id": to_int(item.get("id")),  
    }

def is_valid(row: Dict[str, Any]) -> bool:
    # name is required; ID optional
    return bool(row.get("name"))

UPSERT_SQL = """
insert into public.organizations (name, customer_group_lookup_id)
values %s
on conflict (name)
do update set
  customer_group_lookup_id = excluded.customer_group_lookup_id;
"""

def to_values(row: Dict[str, Any]) -> Tuple[Any, ...]:
    return (
        row["name"],
        row.get("customer_group_lookup_id"),
    )
