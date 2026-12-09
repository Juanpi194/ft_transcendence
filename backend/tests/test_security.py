from app.core.security import hash_password, verify_password


def test_hash_is_not_pwd() -> None:
    pwd = "hello"
    assert hash_password(pwd) != pwd, \
        "The password was not hashed."


def test_verify_correct_password_works() -> None:
    pwd = "hello"
    hashed_pwd = hash_password(pwd)
    assert verify_password(pwd, hashed_pwd), \
        "The verification does not return True when the hashed password " \
        "is the original password hashed."


def test_verify_wrong_password_works() -> None:
    pwd = "hello"
    wrong_pwd = "bye"
    hashed_pwd = hash_password(pwd)
    assert verify_password(wrong_pwd, hashed_pwd) == False, \
        "The verification returns True when the hashed password " \
        "is NOT the original password hashed."


def test_hash_password_makes_different_hashes() -> None:
    pwd = "hello"
    hashed_pwd_1 = hash_password(pwd)
    hashed_pwd_2 = hash_password(pwd)
    assert hashed_pwd_1 != hashed_pwd_2, \
        "The hash result is always the same result."
    assert verify_password(pwd, hashed_pwd_1), \
        "The password verification is wrong."
    assert verify_password(pwd, hashed_pwd_2), \
        "The password verification is wrong."
