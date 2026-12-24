import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.auth import get_current_user


def test_missing_token_is_local_staff():
    user = get_current_user(authorization=None, db=None)
    assert user["sub"] == "local"
    assert isinstance(user.get("name"), str)
    assert "constructor" in user["roles"]
    assert "scheduler_admin" in user["roles"]


def test_login_routes_are_gone():
    from app.main import app

    paths = {getattr(route, "path", "") for route in app.routes}
    assert "/v1/auth/login" not in paths
    assert "/v1/auth/dev-login" not in paths
    assert "/v1/auth/erp-launch" not in paths
    assert "/v1/auth/erp-exchange" not in paths


if __name__ == "__main__":
    test_missing_token_is_local_staff()
    test_login_routes_are_gone()
    print("ok")
