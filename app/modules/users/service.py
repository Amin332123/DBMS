from abc import ABC, abstractmethod



from app.core.pagination import Page, PageParams

from app.modules.users.models import RoleNom, StatutUtilisateur

from app.modules.users.schemas import UserCreate, UserOut, UserUpdate





class UserService(ABC):

    



    @abstractmethod

    def create_user(self, data: UserCreate) -> UserOut:
        raise NotImplementedError



    @abstractmethod

    def get_user(self, user_id: int) -> UserOut:

        raise NotImplementedError



    @abstractmethod

    def list_users(

        self,

        params: PageParams,

        search: str | None = None,
        role: RoleNom | None = None,
        statut: StatutUtilisateur | None = None,
        user_ids: list[int] | None = None,
    ) -> Page[UserOut]:

        raise NotImplementedError



    @abstractmethod

    def update_user(self, user_id: int, data: UserUpdate) -> UserOut:
        raise NotImplementedError

    @abstractmethod
    def set_statut(
        self, user_id: int, statut: StatutUtilisateur
    ) -> UserOut:
        raise NotImplementedError
