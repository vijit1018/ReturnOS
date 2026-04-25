from fastapi import APIRouter, Depends, status

from returnos.api.deps import DbSession, get_current_user, get_optional_current_user
from returnos.schemas.auth import TokenResponse, UserCreate, UserLogin, UserRead
from returnos.services import login_user, register_user

router = APIRouter()


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    payload: UserCreate,
    session: DbSession,
    actor=Depends(get_optional_current_user),
) -> UserRead:
    user = await register_user(session, payload, actor=actor)
    await session.commit()
    return user


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin, session: DbSession) -> TokenResponse:
    token, user = await login_user(session, payload.email, payload.password)
    return TokenResponse(access_token=token, user=user)


@router.get("/me", response_model=UserRead)
async def me(user=Depends(get_current_user)) -> UserRead:
    return user
