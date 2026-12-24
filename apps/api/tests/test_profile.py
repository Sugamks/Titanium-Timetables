from app.auth import create_token, decode_token
from app.services.profile import session_profile


def test_session_profile_includes_email_and_username():
    user = {
        "sub": "12",
        "name": "Suhasas",
        "email": "elementnext335@gmail.com",
        "username": "suhasas",
        "roles": ["scheduler_admin", "constructor", "viewer"],
    }
    profile = session_profile(user)
    assert profile["name"] == "Suhasas"
    assert profile["email"] == "elementnext335@gmail.com"
    assert profile["username"] == "suhasas"
    assert profile["sub"] == "12"
    assert profile["institution"] is None
    assert "erp_database" not in profile
    assert profile["can_construct"] is True
    assert "scheduler_admin" in profile["roles"]


def test_session_profile_hides_construct_for_viewer():
    profile = session_profile({"name": "Teacher", "roles": ["viewer"]})
    assert profile["can_construct"] is False
    assert profile["email"] is None
    assert profile["username"] is None


def test_token_carries_email_for_me():
    token = create_token(
        "12",
        ["viewer"],
        "Suhasas",
        extra={"email": "elementnext335@gmail.com", "username": "suhasas"},
    )
    payload = decode_token(token)
    assert session_profile(payload)["email"] == "elementnext335@gmail.com"
    assert session_profile(payload)["username"] == "suhasas"


if __name__ == "__main__":
    test_session_profile_includes_email_and_username()
    test_session_profile_hides_construct_for_viewer()
    test_token_carries_email_for_me()
    print("ok")
