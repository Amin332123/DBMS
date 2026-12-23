import enum

from sqlalchemy import Enum as SAEnum, ForeignKey, String

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base



class RoleNom(str, enum.Enum):

    CLIENT = "CLIENT"

    GESTIONNAIRE = "GESTIONNAIRE"

    ADMIN = "ADMIN"



class StatutUtilisateur(str, enum.Enum):

    ACTIF = "ACTIF"

    BLOQUE = "BLOQUE"



class Role(Base):

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True)

    nom: Mapped[RoleNom] = mapped_column(SAEnum(RoleNom), unique=True, nullable=False)

    users: Mapped[list["User"]] = relationship(back_populates="role")



class User(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    nom: Mapped[str] = mapped_column(String(100), nullable=False)

    prenom: Mapped[str] = mapped_column(String(100), nullable=False)

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    statut: Mapped[StatutUtilisateur] = mapped_column(

        SAEnum(StatutUtilisateur), default=StatutUtilisateur.ACTIF, nullable=False

    )
    hashed_password: Mapped[str] = mapped_column(String(255), unique=True , nullable=False)

    id_role: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)

    role: Mapped[Role] = relationship(back_populates="users")

