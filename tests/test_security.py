import base64

import pytest

from ticketing.security import (
    KEY_LENGTH,
    SALT_LENGTH,
    SCRYPT_N,
    SCRYPT_P,
    SCRYPT_R,
    hash_password,
    verify_password,
)

PASSWORD = "password123"


def make_encoded_hash(
    *,
    n: object = SCRYPT_N,
    r: object = SCRYPT_R,
    p: object = SCRYPT_P,
    salt: bytes = b"s" * SALT_LENGTH,
    key: bytes = b"k" * KEY_LENGTH,
) -> str:
    encoded_salt = base64.b64encode(salt).decode("ascii")
    encoded_key = base64.b64encode(key).decode("ascii")
    return f"scrypt${n}${r}${p}${encoded_salt}${encoded_key}"


@pytest.fixture(scope="module")
def valid_hash() -> str:
    return hash_password(PASSWORD)


def test_hash_password_uses_scrypt_and_random_salt() -> None:
    first = hash_password(PASSWORD)
    second = hash_password(PASSWORD)

    assert first.startswith(f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}$")
    assert first != second
    assert verify_password(PASSWORD, first)
    assert verify_password(PASSWORD, second)


def test_verify_password_accepts_correct_password(valid_hash: str) -> None:
    assert verify_password(PASSWORD, valid_hash) is True


def test_verify_password_rejects_wrong_password(valid_hash: str) -> None:
    assert verify_password("wrong-password", valid_hash) is False


@pytest.mark.parametrize(
    "encoded_hash",
    [
        "",
        "scrypt",
        "scrypt$1$2$3",
        "pbkdf2$16384$8$1$c2FsdA==$a2V5",
        make_encoded_hash(n="not-an-integer"),
        make_encoded_hash(r="not-an-integer"),
        make_encoded_hash(p="not-an-integer"),
        make_encoded_hash(n=0),
        make_encoded_hash(n=3),
        make_encoded_hash(n=-16384),
        "scrypt$16384$8$1$not-base64!$a2V5",
    ],
)
def test_verify_password_rejects_malformed_hashes(encoded_hash: str) -> None:
    assert verify_password(PASSWORD, encoded_hash) is False


def test_verify_password_rejects_oversized_scrypt_cost() -> None:
    assert verify_password(PASSWORD, make_encoded_hash(n=2**1000)) is False


def test_verify_password_rejects_nonstandard_cost_parameters() -> None:
    assert verify_password(PASSWORD, make_encoded_hash(n=2, r=1, p=1)) is False


def test_verify_password_rejects_invalid_salt_length() -> None:
    assert verify_password(PASSWORD, make_encoded_hash(salt=b"short")) is False


def test_verify_password_rejects_invalid_key_length() -> None:
    assert verify_password(PASSWORD, make_encoded_hash(key=b"short")) is False
