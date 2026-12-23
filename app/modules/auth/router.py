from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.service import Auth
from app.modules.auth.schemas import LoginRequest, TokenResponse, TokenRequest, RefreshResponse
from app.modules.users.repository import UserRepository

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(db: Session = Depends(get_db)) -> Auth:
    return Auth(UserRepository(db))


@router.post("/login", response_model=TokenResponse)
def login_user(
    user_data: LoginRequest,
    auth: Auth = Depends(get_auth_service),
) -> TokenResponse:
    return auth.login(user_data)


"""@router.post("/refresh", response_model=TokenResponse) 
def refresh_token(
    refresh: TokenRequest , 
    auth: Auth = Depends(get_auth_service)
) -> TokenResponse : 
    return auth.refresh(refresh)
"""

@router.post("/refresh", response_model=RefreshResponse)
def refresh_token(
     refresh: TokenRequest,
     service=Depends(get_auth_service),
    ):
    return service.refresh(refresh.refresh)