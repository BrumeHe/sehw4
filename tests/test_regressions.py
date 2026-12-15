from datetime import UTC, datetime, timedelta

import pytest

from ticketing.database import Database
from ticketing.errors import NotFoundError, PermissionDeniedError
from ticketing.models.entities import Category, User
from ticketing.models.enums import (
    AccountStatus,
    NotificationType,
    Role,
    SessionStatus,
)
from ticketing.repositories.events import CategoryRepository
from ticketing.repositories.support import AuditLogRepository
from ticketing.repositories.users import UserRepository
from ticketing.services.events import EventInput, EventService, TicketTypeInput
from ticketing.services.registrations import RegistrationService
from ticketing.services.support import NotificationService

NOW = datetime(2026, 4, 1, 9, 0, tzinfo=UTC)


def create_user(
    database: Database,
    suffix: str,
    roles: tuple[Role, ...],
) -> User:
    return UserRepository(database).create(
        User(
            student_id=f"student-{suffix}",
            username=f"user-{suffix}",
            password_hash="hash",
            name=f"User {suffix}",
            account_status=AccountStatus.ACTIVE,
            created_at=NOW,
            roles=roles,
        )
    )


def create_notification(database: Database, user_id: int) -> int:
    notification = NotificationService(database).send(
        user_id,
        NotificationType.GENERAL,
        "Test notification",
    )
    return notification.notification_id


def test_disabled_user_cannot_list_notifications(database: Database) -> None:
    user = create_user(database, "disabled-list", (Role.PARTICIPANT,))
    create_notification(database, user.user_id)
    UserRepository(database).update_account_status(
        user.user_id,
        AccountStatus.DISABLED,
    )

    with pytest.raises(PermissionDeniedError, match="禁用"):
        NotificationService(database).list_for_user(user.user_id)


def test_disabled_user_cannot_mark_notification_read(database: Database) -> None:
    user = create_user(database, "disabled-read", (Role.PARTICIPANT,))
    notification_id = create_notification(database, user.user_id)
    UserRepository(database).update_account_status(
        user.user_id,
        AccountStatus.DISABLED,
    )

    with pytest.raises(PermissionDeniedError, match="禁用"):
        NotificationService(database).mark_read(user.user_id, notification_id)


def test_admin_cannot_cancel_session_of_another_users_draft(
    database: Database,
) -> None:
    organizer = create_user(
        database,
        "draft-organizer",
        (Role.PARTICIPANT, Role.ORGANIZER),
    )
    admin = create_user(database, "draft-admin", (Role.ADMIN,))
    category = CategoryRepository(database).create(
        Category(name="Draft category", enabled=True)
    )
    events = EventService(database, lambda: NOW)
    event = events.create_event(
        organizer.user_id,
        EventInput(
            category_id=category.category_id,
            title="Draft event",
            start_time=NOW + timedelta(days=2),
            end_time=NOW + timedelta(days=2, hours=2),
            location="Main Hall",
            registration_deadline=NOW + timedelta(days=1),
            description="Draft description",
            contact="organizer@example.com",
            ticket_types=(TicketTypeInput("Standard", 2),),
        ),
    )
    session = events.list_sessions(event.event_id)[0]

    with pytest.raises(PermissionDeniedError, match="草稿"):
        events.cancel_session(admin.user_id, session.session_id, "Admin intervention")

    assert events.get_session(session.session_id).status is SessionStatus.SCHEDULED


def test_unknown_actor_registration_preserves_not_found_error(
    database: Database,
) -> None:
    with pytest.raises(NotFoundError, match="用户不存在"):
        RegistrationService(database).register(1, 1)

    logs = AuditLogRepository(database).list_recent(action="REGISTER_EVENT")
    assert len(logs) == 1
    assert logs[0].actor_id is None
    assert logs[0].result.value == "FAILURE"
