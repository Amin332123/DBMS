from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from jose import jwt, JWTError
from pwdlib import PasswordHash

from app.core.config import settings
from app.modules.auth.schemas import LoginRequest, TokenResponse, TokenRequest
from app.modules.users.mapper import user_to_out
from app.modules.users.models import StatutUtilisateur, User
from app.modules.users.repository import UserRepository

password_hash = PasswordHash.recommended()


class Auth:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    def login(self, data: LoginRequest) -> TokenResponse:
        user = self.repository.get_by_email(data.email)
        if user is None or not password_hash.verify(
            data.password, user.hashed_password
        ):
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password",
            )

        if user.statut != StatutUtilisateur.ACTIF:
            raise HTTPException(status_code=401, detail="This user is blocked")

        return TokenResponse(
            user=user_to_out(user),
            access_token=self._create_token(
                user,
                timedelta(minutes=settings.expire_minutes_access),
                "access",
            ),
            refresh_token=self._create_token(
                user,
                timedelta(minutes=settings.expire_minutes_refresh),
                "refresh",
            ),
        )
    
    def refresh(self , refresh) : 
        payload = Auth.verify_token(refresh, "refresh")
        if payload is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired refresh token",
            )
        user_id = int(payload["id"])
        
        user = self.repository.get_by_id(user_id)
        
        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found",
            )
    
        if user.statut != StatutUtilisateur.ACTIF:
            raise HTTPException(
                status_code=401,
                detail="User account is inactive",
            )
    
        new_access_token =self._create_token(user, timedelta(minutes=settings.expire_minutes_access), "access")
    
        return {
            "access_token": new_access_token,
            "token_type": "bearer",
        }

    @staticmethod
    def _create_token(
        
        user: User,
        lifetime: timedelta,
        token_type: str,
    ) -> str:
        payload = {
            "sub": user.email,
            "id": user.id,
            "type": token_type,
            "exp": datetime.now(UTC) + lifetime,
        }
        return jwt.encode(
            payload,
            settings.secret_key,
            algorithm=settings.algorithm,
        ) 
    @staticmethod
    def verify_token( token: str, expected_type: str):
        try:
            payload = jwt.decode(
                token,
                settings.secret_key,
                algorithms=[settings.algorithm],
            )
    
            if payload.get("type") != expected_type:
                return None
    
            if not payload.get("sub"):
                return None
    
            return payload
    
        except JWTError:
            return None
        
 