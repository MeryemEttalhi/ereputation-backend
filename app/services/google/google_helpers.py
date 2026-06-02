from datetime import datetime
from typing import Optional

_STAR_RATING = {
    "ONE": 1.0, "TWO": 2.0, "THREE": 3.0, "FOUR": 4.0, "FIVE": 5.0,
}


def _extract_id(resource_name: str) -> str:
    """'accounts/111' → '111' | 'locations/222' → '222'"""
    return resource_name.split("/")[-1]


def _parse_address(storefront: Optional[dict]) -> Optional[str]:
    if not storefront:
        return None
    parts = storefront.get("addressLines", []) + [storefront.get("locality", "")]
    return ", ".join(p for p in parts if p) or None


def _parse_date(iso_str: Optional[str]) -> Optional[datetime]:
    if not iso_str:
        return None
    return datetime.fromisoformat(iso_str.replace("Z", "+00:00")).replace(tzinfo=None)
