from app.core.exceptions import ConflictException, NotFoundException



class UserNotFoundException(NotFoundException):

    def __init__(self, user_id: int):

        super().__init__(f"User {user_id} not found")



class EmailAlreadyUsedException(ConflictException):

    def __init__(self, email: str):

        super().__init__(f"Email {email} is already used")
