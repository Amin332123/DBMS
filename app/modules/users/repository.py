from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.users.models import Role, RoleNom, User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_role_by_nom(self, nom: RoleNom) -> Role | None:
        return self.db.scalar(select(Role).where(Role.nom == nom))

    def list_users(
        self,
        *,
        offset: int,
        limit: int,
        search: str | None = None,
        role: RoleNom | None = None,
        statut=None,
        user_ids: list[int] | None = None,
        sort: str | None = None,
        order: str = "asc",
    ) -> tuple[list[User], int]:
        stmt = select(User).join(Role)

        if search:
            like = f"%{search}%"
            stmt = stmt.where(
                or_(
                    User.nom.ilike(like),
                    User.prenom.ilike(like),
                    User.email.ilike(like),
                )
            )

        if role:
            stmt = stmt.where(Role.nom == role)

        if statut:
            stmt = stmt.where(User.statut == statut)

        if user_ids is not None:
            stmt = stmt.where(User.id.in_(user_ids))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

        column = {"nom": User.nom, "email": User.email, "id": User.id}.get(sort or "id", User.id)
        stmt = stmt.order_by(column.desc() if order == "desc" else column.asc())

        return list(self.db.scalars(stmt.offset(offset).limit(limit)).unique()), total

    def add(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user
