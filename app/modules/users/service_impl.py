import logging



from sqlalchemy.exc import IntegrityError

from sqlalchemy.orm import Session



from app.core.pagination import Page, PageParams

from app.modules.users.exceptions import EmailAlreadyUsedException, UserNotFoundException

from app.modules.users.mapper import user_to_out

from app.modules.users.models import RoleNom, StatutUtilisateur, User

from app.modules.users.repository import UserRepository

from app.modules.users.schemas import UserCreate, UserOut, UserUpdate

from app.modules.users.service import UserService



logger = logging.getLogger(__name__)





class UserServiceImpl(UserService):

    



    def __init__(self, db: Session, repository: UserRepository):

        self.db = db

        self.repository = repository



    def create_user(self, data: UserCreate) -> UserOut:

        if self.repository.get_by_email(data.email) is not None:

            raise EmailAlreadyUsedException(data.email)

        role = self.repository.get_role_by_nom(data.role)

        user = User(

            nom=data.nom,

            prenom=data.prenom,

            email=data.email,

            statut=StatutUtilisateur.ACTIF,

            id_role=role.id,

        )

        try:

            self.repository.add(user)

            self.db.commit()

        except IntegrityError:

            self.db.rollback()

            raise EmailAlreadyUsedException(data.email)

        self.db.refresh(user)

        logger.info("User created id=%s email=%s role=%s", user.id, user.email, data.role)

        return user_to_out(user)



    def get_user(self, user_id: int) -> UserOut:

        user = self.repository.get_by_id(user_id)

        if user is None:

            raise UserNotFoundException(user_id)

        return user_to_out(user)



    def list_users(

        self,

        params: PageParams,

        search: str | None = None,

        role: RoleNom | None = None,

        statut: StatutUtilisateur | None = None,

    ) -> Page[UserOut]:

        users, total = self.repository.list_users(

            offset=params.offset,

            limit=params.size,

            search=search,

            role=role,

            statut=statut,

            sort=params.sort,

            order=params.order,

        )

        return Page(

            items=[user_to_out(u) for u in users],

            total=total,

            page=params.page,

            size=params.size,

        )



    def update_user(self, user_id: int, data: UserUpdate) -> UserOut:

        user = self.repository.get_by_id(user_id)

        if user is None:

            raise UserNotFoundException(user_id)

        if data.email is not None and data.email != user.email:

            existing = self.repository.get_by_email(data.email)

            if existing is not None:

                raise EmailAlreadyUsedException(data.email)

            user.email = data.email

        if data.nom is not None:

            user.nom = data.nom

        if data.prenom is not None:

            user.prenom = data.prenom

        try:

            self.db.commit()

        except IntegrityError:

            self.db.rollback()

            raise EmailAlreadyUsedException(data.email or user.email)

        self.db.refresh(user)

        logger.info("User updated id=%s", user.id)

        return user_to_out(user)



    def set_statut(self, user_id: int, statut: StatutUtilisateur) -> UserOut:

        user = self.repository.get_by_id(user_id)

        if user is None:

            raise UserNotFoundException(user_id)

        user.statut = statut

        self.db.commit()

        self.db.refresh(user)

        logger.info("User statut changed id=%s statut=%s", user.id, statut)

        return user_to_out(user)
