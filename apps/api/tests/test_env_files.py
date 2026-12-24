from pathlib import Path

from app.config import _API_DIR, _ROOT_DIR, _env_files


def test_env_files_use_repo_root_not_api_dir():
    files = [Path(p).resolve() for p in _env_files()]
    assert (_API_DIR / ".env").resolve() not in files
    root = (_ROOT_DIR / ".env").resolve()
    if root.is_file():
        assert root in files


if __name__ == "__main__":
    test_env_files_use_repo_root_not_api_dir()
    print("ok")
