from app.services.names import is_plain_name, require_plain_name


def test_plain_names_allow_school_labels():
    assert is_plain_name("GRADE 1")
    assert is_plain_name("O'BRIEN")
    assert is_plain_name("MATHS-I")
    assert is_plain_name("2026-27")
    assert require_plain_name("  Ada Lovelace  ") == "Ada Lovelace"


def test_plain_names_reject_emoji_and_symbols():
    assert not is_plain_name("Maths 😀")
    assert not is_plain_name("Grade@1")
    assert not is_plain_name("A#B")
    try:
        require_plain_name("Teacher 🎉", "Teacher name")
        raise AssertionError("emoji name was accepted")
    except ValueError as exc:
        assert "letters" in str(exc).lower()
