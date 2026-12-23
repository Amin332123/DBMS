from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import ForbiddenException
from app.modules.auth.service import Auth
from app.modules.users.models import RoleNom, StatutUtilisateur, User
from app.modules.users.repository import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(credentials=Depends(bearer_scheme), db: Session = Depends(get_db)):
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Missing access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = Auth.verify_token(credentials.credentials, "access")
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = UserRepository(db).get_by_id(payload.get("id"))
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    if user.statut != StatutUtilisateur.ACTIF:
        raise ForbiddenException("This user is blocked")

    return user


def require_roles(*roles: RoleNom):
    def check_role(current_user: User = Depends(get_current_user)):
        if current_user.role.nom not in roles:
            raise ForbiddenException("Insufficient permissions")
        return current_user

    return check_role
