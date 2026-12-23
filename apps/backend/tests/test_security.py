from app.core.security import hash_password, verify_password


def test_password_is_hashed():
    password = "MyStrongPassword123!"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_correct_password_is_verified():
    password = "MyStrongPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_incorrect_password_is_rejected():
    hashed = hash_password("MyStrongPassword123!")

    assert verify_password("WrongPassword123!", hashed) is False