import base64

import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from ticketing.database import Database
from ticketing.errors import NotFoundError, ValidationError
from ticketing.security import KEY_LENGTH, SALT_LENGTH, verify_password
from ticketing.services.check_in import CheckInService
from ticketing.services.registrations import RegistrationService

SALT = base64.b64encode(b"s" * SALT_LENGTH).decode("ascii")
KEY = base64.b64encode(b"k" * KEY_LENGTH).decode("ascii")


@given(n=st.integers(min_value=0, max_value=2**1024))
@settings(max_examples=200, deadline=None)
def test_fuzz_scrypt_cost_never_raises(n: int) -> None:
    encoded_hash = f"scrypt${n}$8$1${SALT}${KEY}"

    assert verify_password("password123", encoded_hash) is False


@given(encoded_hash=st.text(max_size=300))
@settings(max_examples=200, deadline=None)
def test_fuzz_password_hash_text_never_raises(encoded_hash: str) -> None:
    assert isinstance(verify_password("password123", encoded_hash), bool)


@given(code=st.text(max_size=300))
@settings(max_examples=200, deadline=None)
def test_fuzz_dynamic_code_parser_has_controlled_failures(code: str) -> None:
    try:
        ticket_id, window, signature = CheckInService._parse_code(code)
    except ValidationError:
        return

    assert ticket_id > 0
    assert window >= 0
    assert signature


@given(actor_id=st.integers(min_value=1, max_value=64))
@settings(
    max_examples=25,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
def test_fuzz_unknown_actor_has_controlled_failure(
    database: Database,
    actor_id: int,
) -> None:
    with pytest.raises(NotFoundError):
        RegistrationService(database).register(actor_id, 1)
