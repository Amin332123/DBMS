from sqlalchemy import select

from app.core.database import SessionLocal

from app.modules.users.models import Role, RoleNom, StatutUtilisateur, User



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

            db.add(User(

                nom="Admin", prenom="FinBank",

                email="admin@finbank.ma",

                statut=StatutUtilisateur.ACTIF,

                id_role=roles[RoleNom.ADMIN].id,

            ))

        db.commit()

    print("Seed done: 3 roles + 1 admin")



if __name__ == "__main__":

    seed()
