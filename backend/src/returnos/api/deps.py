from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from returnos.core.security import decode_token
from returnos.db.session import get_db_session
from returnos.repositories import get_user_by_id

DbSession = Annotated[AsyncSession, Depends(get_db_session)]
security = HTTPBearer(auto_error=False)


async def get_current_user(
    session: DbSession, credentials: HTTPAuthorizationCredentials | None = Depends(security)
):
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    payload = decode_token(credentials.credentials)
    user = await get_user_by_id(session, payload["sub"])
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user
