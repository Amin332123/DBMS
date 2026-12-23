import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pwdlib import PasswordHash
from sqlalchemy import select

from app.core.database import SessionLocal
from app.modules.users.models import Role, RoleNom, StatutUtilisateur, User

password_hash = PasswordHash.recommended()


def seed() -> None:
    with SessionLocal() as db:
        roles = {}

        for nom in RoleNom:
            role = db.scalar(select(Role).where(Role.nom == nom))

            if role is None:
                role = Role(nom=nom)
                db.add(role)
                db.flush()

            roles[nom] = role

        admin = db.scalar(select(User).where(User.email == "admin@finbank.ma"))
        if admin is None:
            admin_password = os.getenv("ADMIN_PASSWORD", "Admin123!")
            admin = User(
                nom="Admin",
                prenom="FinBank",
                email="admin@finbank.ma",
                statut=StatutUtilisateur.ACTIF,
                id_role=roles[RoleNom.ADMIN].id,
                hashed_password=password_hash.hash(admin_password),
            )
            db.add(admin)
            db.flush()
        elif not admin.hashed_password:
            admin_password = os.getenv("ADMIN_PASSWORD", "Admin123!")
            admin.hashed_password = password_hash.hash(admin_password)

        db.commit()
        admin_id = admin.id

    print(f"Seed complete. Admin user ID: {admin_id}")


if __name__ == "__main__":
    seed()
