import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def test_erp_modules_are_gone():
    for name in (
        "app.services.sync_erp",
        "app.services.save_erp",
        "app.services.save_ttv2",
        "app.services.erp_login",
        "app.services.poc_catalog",
        "app.routers.sync",
    ):
        try:
            importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        raise AssertionError(name)


def test_erp_routes_are_gone():
    from app.main import app, health

    paths = {getattr(route, "path", "") for route in app.routes}
    assert "/v1/sync/erp/pull" not in paths
    assert "/v1/sync/erp/pull-service" not in paths
    assert "/v1/operations/day/import-leaves" not in paths
    assert "/v1/operations/absences/from-leave" not in paths
    assert "/v1/operations/day/biometric" not in paths
    assert "/v1/operations/day/import-biometric" not in paths
    assert "/v1/publish/periods" not in paths
    assert not any(path.startswith("/v1/publish/section") for path in paths)
    assert not any(path.startswith("/v1/publish/teacher") for path in paths)
    body = health()
    assert body["ok"] is True
    assert "erp_mysql_enabled" not in body
    assert "erp_mysql_database" not in body


if __name__ == "__main__":
    test_erp_modules_are_gone()
    test_erp_routes_are_gone()
    print("ok")
