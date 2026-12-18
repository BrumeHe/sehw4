def role_bits(
    participant: bool,
    organizer: bool,
    check_in_staff: bool,
    admin: bool,
) -> int:
    return (
        int(participant)
        + 2 * int(organizer)
        + 4 * int(check_in_staff)
        + 8 * int(admin)
    )


def has_required_role(user_roles: int, required_roles: int) -> bool:
    return required_roles != 0 and (user_roles & required_roles) != 0


def account_is_active(status: str) -> bool:
    return status == "ACTIVE"


def password_length_valid(length: int) -> bool:
    return 8 <= length <= 128


def registration_fields_valid(
    student_id_length: int,
    username_length: int,
    password_length: int,
    name_length: int,
) -> bool:
    return (
        student_id_length > 0
        and username_length > 0
        and name_length > 0
        and password_length_valid(password_length)
    )


def application_submission_allowed(
    already_organizer: bool,
    has_pending_application: bool,
    material_length: int,
) -> bool:
    return not already_organizer and not has_pending_application and material_length > 0


def application_review_allowed(status: str, approve: bool, comment_length: int) -> bool:
    return status == "PENDING" and (approve or comment_length > 0)


def event_review_allowed(status: str, approve: bool, comment_length: int) -> bool:
    return status == "PENDING_REVIEW" and (approve or comment_length > 0)


def category_name_valid(length: int) -> bool:
    return length > 0


def category_usable(enabled: bool) -> bool:
    return enabled


def event_editable(status: str) -> bool:
    return status == "DRAFT" or status == "REJECTED"


def event_submission_allowed(
    status: str,
    scheduled_sessions: int,
    sessions_with_tickets: int,
) -> bool:
    return (
        (status == "DRAFT" or status == "REJECTED")
        and scheduled_sessions > 0
        and sessions_with_tickets == scheduled_sessions
    )


def event_cancellation_allowed(
    is_admin: bool,
    is_owner: bool,
    status: str,
    reason_length: int,
) -> bool:
    if not is_admin and not is_owner:
        return False
    if is_admin and not is_owner and status == "DRAFT":
        return False
    if status not in ("DRAFT", "PENDING_REVIEW", "PUBLISHED"):
        return False
    return reason_length > 0


def session_cancellation_allowed(
    is_admin: bool,
    is_owner: bool,
    event_status: str,
    session_status: str,
    reason_length: int,
) -> bool:
    if not is_admin and not is_owner:
        return False
    if is_admin and not is_owner and event_status == "DRAFT":
        return False
    if session_status != "SCHEDULED":
        return False
    if event_status in ("CANCELLED", "ENDED"):
        return False
    return reason_length > 0


def event_should_end(total: int, ended: int, cancelled: int) -> bool:
    return total > 0 and ended > 0 and cancelled >= 0 and ended + cancelled == total


def registration_participant_allowed(
    is_admin: bool,
    is_owner: bool,
    is_staff: bool,
) -> bool:
    return not is_admin and not is_owner and not is_staff


def registration_request_allowed(
    event_status: str,
    session_status: str,
    now: int,
    deadline: int,
    end: int,
    has_current_registration: bool,
) -> bool:
    return (
        event_status == "PUBLISHED"
        and session_status == "SCHEDULED"
        and now < deadline
        and now < end
        and not has_current_registration
    )


def next_waitlist_position(capacity: int, waiting: int) -> int:
    if capacity <= 0 or waiting < 0:
        return -1
    if waiting >= capacity // 2:
        return -1
    return waiting + 1


def registration_cancellable(status: str) -> bool:
    return status in ("CONFIRMED", "WAITLISTED")


def should_promote(cancelled_status: str, waitlist_count: int) -> bool:
    return cancelled_status == "CONFIRMED" and waitlist_count > 0


def registration_after_session_end(status: str) -> str:
    if status == "CONFIRMED":
        return "ABSENT"
    if status == "WAITLISTED":
        return "CANCELLED"
    return status


def registration_after_event_cancel(status: str) -> str:
    if status in ("CONFIRMED", "WAITLISTED"):
        return "CANCELLED"
    return status


def check_in_time_allowed(now: int, start: int, end: int) -> bool:
    return start - 60 * 60 * 1000000 <= now <= end


def dynamic_code_parts_valid(
    ticket_id: int,
    window: int,
    signature_length: int,
) -> bool:
    return ticket_id > 0 and window >= 0 and signature_length > 0


def dynamic_code_current(code_window: int, current_window: int) -> bool:
    return code_window == current_window


def check_in_allowed(
    event_status: str,
    session_status: str,
    is_assigned: bool,
    registration_session: int,
    target_session: int,
    registration_status: str,
    ticket_redeemed: bool,
) -> bool:
    return (
        event_status == "PUBLISHED"
        and session_status == "SCHEDULED"
        and is_assigned
        and registration_session == target_session
        and registration_status == "CONFIRMED"
        and not ticket_redeemed
    )


def code_generation_allowed(
    event_status: str,
    session_status: str,
    now: int,
    end: int,
) -> bool:
    return event_status == "PUBLISHED" and session_status == "SCHEDULED" and now < end


def event_data_access_allowed(is_admin: bool, is_owner: bool) -> bool:
    return is_admin or is_owner


def admin_disable_allowed(actor_id: int, target_id: int, target_status: str) -> bool:
    return actor_id != target_id and target_status == "ACTIVE"


def ticket_capacity_valid(capacity: int) -> bool:
    return capacity > 0


def names_unique(unique_count: int, total_count: int) -> bool:
    return unique_count == total_count


def session_times_valid(start: int, end: int, deadline: int) -> bool:
    return start < end and deadline <= start


def staff_assignment_allowed(event_status: str) -> bool:
    return event_status not in ("CANCELLED", "ENDED")
