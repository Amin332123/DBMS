from app.modules.users.models import User

from app.modules.users.schemas import UserOut



def user_to_out(user: User) -> UserOut:

    return UserOut(

        id=user.id,

        nom=user.nom,

        prenom=user.prenom,

        email=user.email,

        statut=user.statut,

        role=user.role.nom,

    )
