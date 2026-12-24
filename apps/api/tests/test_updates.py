import hashlib
import io
import json
import zipfile
from pathlib import Path

from app.updates import (
    UpdateError,
    allowed_download,
    apply_script,
    check_manifest,
    is_newer,
    release_from_github,
    stage_release,
)


def test_newer_version_is_detected():
    assert is_newer("0.1.0", "0.2.0") is True
    assert is_newer("0.2.0", "0.2.0") is False
    assert is_newer("0.2.0", "0.1.9") is False
    assert is_newer("v1.0.0", "1.0.1") is True


def test_bitbucket_download_host_is_allowed():
    manifest = "https://api.bitbucket.org/2.0/repositories/acme/scheduling-platform/downloads/latest.json"
    zip_url = "https://api.bitbucket.org/2.0/repositories/acme/scheduling-platform/downloads/TitaniumTimetables-0.2.0-windows.zip"
    assert allowed_download(manifest, zip_url, "") == zip_url


def test_other_hosts_need_an_allow_list():
    manifest = "https://updates.example.edu/latest.json"
    zip_url = "https://cdn.example.edu/TitaniumTimetables-0.2.0-windows.zip"
    try:
        allowed_download(manifest, zip_url, "")
        raise AssertionError("expected rejection")
    except UpdateError:
        pass
    assert allowed_download(manifest, zip_url, "cdn.example.edu") == zip_url


def test_http_and_foreign_hosts_are_rejected():
    manifest = "https://api.bitbucket.org/2.0/repositories/acme/scheduling-platform/downloads/latest.json"
    for url in (
        "http://api.bitbucket.org/2.0/repositories/acme/scheduling-platform/downloads/app.zip",
        "https://evil.example/app.zip",
        "https://user:secret@api.bitbucket.org/app.zip",
    ):
        try:
            allowed_download(manifest, url, "")
            raise AssertionError(f"expected rejection for {url}")
        except UpdateError:
            pass


def test_stage_release_verifies_sha256_and_finds_the_exe(tmp_path: Path):
    payload = _zip({"TitaniumTimetables.exe": b"exe", "_internal/app.py": b"print(1)"})
    digest = hashlib.sha256(payload).hexdigest()
    root = stage_release(payload, digest, tmp_path / "staging")
    assert (root / "TitaniumTimetables.exe").read_bytes() == b"exe"
    assert (root / "_internal" / "app.py").read_bytes() == b"print(1)"


def test_stage_release_accepts_a_single_top_folder(tmp_path: Path):
    payload = _zip({"TitaniumTimetables/TitaniumTimetables.exe": b"exe"})
    digest = hashlib.sha256(payload).hexdigest()
    root = stage_release(payload, digest, tmp_path / "staging")
    assert root.name == "TitaniumTimetables"
    assert (root / "TitaniumTimetables.exe").is_file()


def test_stage_release_rejects_a_bad_hash_and_zip_slip(tmp_path: Path):
    payload = _zip({"TitaniumTimetables.exe": b"exe"})
    try:
        stage_release(payload, "0" * 64, tmp_path / "bad-hash")
        raise AssertionError("expected hash failure")
    except UpdateError:
        pass
    slipped = _zip({"../outside.txt": b"nope", "TitaniumTimetables.exe": b"exe"})
    digest = hashlib.sha256(slipped).hexdigest()
    try:
        stage_release(slipped, digest, tmp_path / "slip")
        raise AssertionError("expected zip slip rejection")
    except UpdateError:
        pass
    assert not (tmp_path / "outside.txt").exists()


def test_apply_script_keeps_env_and_mirrors_internal():
    text = apply_script()
    assert "/XF .env" in text
    assert "/MIR" in text
    assert "_internal" in text


def test_manifest_comparison():
    body = json.dumps(
        {
            "version": "0.2.0",
            "notes": "Bell times",
            "url": "https://api.bitbucket.org/2.0/repositories/acme/scheduling-platform/downloads/app.zip",
            "sha256": "ab" * 32,
        }
    ).encode()

    def fake_fetch(url: str, user: str, token: str, limit: int) -> bytes:
        assert "latest.json" in url
        assert user == "me"
        assert token == "app-password"
        return body

    found = check_manifest(
        current="0.1.0",
        manifest_url="https://api.bitbucket.org/2.0/repositories/acme/scheduling-platform/downloads/latest.json",
        user="me",
        token="app-password",
        extra_hosts="",
        fetch=fake_fetch,
    )
    assert found["available"] is True
    assert found["version"] == "0.2.0"
    assert found["notes"] == "Bell times"
    assert "url" not in found


def test_github_release_offers_a_newer_msi():
    sha = "ab" * 32
    found = release_from_github(
        {
            "tag_name": "v0.2.0",
            "body": "Fixes the bell times.",
            "assets": [
                {
                    "name": "TitaniumTimetables.msi",
                    "browser_download_url": "https://github.com/acme/timetables/releases/download/v0.2.0/TitaniumTimetables.msi",
                    "digest": f"sha256:{sha}",
                }
            ],
        },
        "0.1.0",
    )
    assert found is not None
    assert found["version"] == "0.2.0"
    assert found["sha256"] == sha
    assert release_from_github({"tag_name": "v0.1.0", "assets": []}, "0.1.0") is None


def _zip(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, data in members.items():
            archive.writestr(name, data)
    return buf.getvalue()


if __name__ == "__main__":
    import tempfile

    test_newer_version_is_detected()
    test_bitbucket_download_host_is_allowed()
    test_other_hosts_need_an_allow_list()
    test_http_and_foreign_hosts_are_rejected()
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        test_stage_release_verifies_sha256_and_finds_the_exe(root / "a")
        test_stage_release_accepts_a_single_top_folder(root / "b")
        test_stage_release_rejects_a_bad_hash_and_zip_slip(root / "c")
    test_apply_script_keeps_env_and_mirrors_internal()
    test_manifest_comparison()
    test_github_release_offers_a_newer_msi()
    print("ok")
