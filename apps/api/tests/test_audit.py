from app.services.audit import actor_label


def test_actor_label_is_username_only():
    assert actor_label({"name": "Nayaz Ahmed", "username": "DAL01112610002"}) == "DAL01112610002"
    assert actor_label({"name": "Super Admin", "username": "admin"}) == "admin"
    assert actor_label({"name": "Admin"}) == "Unknown"
    assert actor_label({}) == "Unknown"


if __name__ == "__main__":
    test_actor_label_is_username_only()
    print("ok")
