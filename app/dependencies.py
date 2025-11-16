from typing import Optional

from fastapi import Header, HTTPException, status


async def get_account_id(
    id_account: Optional[str] = Header(None, alias="id-account"),
) -> str:
    """Ensure the downstream gateway propagated the authenticated account id."""
    if not id_account:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing id-account header",
        )
    return id_account


