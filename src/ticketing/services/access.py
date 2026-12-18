from ticketing.database import Database
from ticketing.errors import NotFoundError, PermissionDeniedError
from ticketing.models.entities import User
from ticketing.models.enums import Role
from ticketing.repositories.users import UserRepository
from ticketing.rules import account_is_active, has_required_role, role_bits


class AccessControl:
    def __init__(self, database: Database) -> None:
        self.users = UserRepository(database)

    def get_active_user(self, user_id: int) -> User:
        user = self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError("用户不存在")
        if not account_is_active(user.account_status.value):
            raise PermissionDeniedError("账号已被禁用")
        return user

    def require_role(self, user_id: int, *roles: Role) -> User:
        user = self.get_active_user(user_id)
        user_mask = role_bits(
            Role.PARTICIPANT in user.roles,
            Role.ORGANIZER in user.roles,
            Role.CHECK_IN_STAFF in user.roles,
            Role.ADMIN in user.roles,
        )
        required_mask = role_bits(
            Role.PARTICIPANT in roles,
            Role.ORGANIZER in roles,
            Role.CHECK_IN_STAFF in roles,
            Role.ADMIN in roles,
        )
        if not has_required_role(user_mask, required_mask):
            raise PermissionDeniedError("当前账号没有执行此操作的权限")
        return user
