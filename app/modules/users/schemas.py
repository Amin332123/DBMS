from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.modules.users.models import RoleNom, StatutUtilisateur



class UserCreate(BaseModel):

    nom: str = Field(min_length=1, max_length=100)

    prenom: str = Field(min_length=1, max_length=100)

    email: EmailStr

    role: RoleNom

    password : str

class UserUpdate(BaseModel):

    nom: str | None = Field(default=None, min_length=1, max_length=100)

    prenom: str | None = Field(default=None, min_length=1, max_length=100)

    email: EmailStr | None = None

    password : str | None = None
    
class UserStatusUpdate(BaseModel):
    statut: StatutUtilisateur


class UserOut(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    nom: str

    prenom: str

    email: str

    statut: StatutUtilisateur

    role: RoleNom
