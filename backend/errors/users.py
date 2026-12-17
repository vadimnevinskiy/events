class UserNotFound(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        super().__init__(f"User {self.user_id} not found")


class UserAlreadyExists(Exception):
    def __init__(self, email: str):
        self.email = email
        super().__init__(f" User with email {self.email} already exists")


class UserCanNotBeDeleted(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        super().__init__(f" User {self.user_id} can not be deleted")
