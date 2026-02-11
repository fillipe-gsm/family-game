from family_game.models.group import Group


def test_group(tmp_db):
    Group.create(name="white", color="#ffffff")

    assert Group.select().count() == 1, "one group should have been created"

    group = Group.select().first()
    assert group.name == "white"
    assert group.color == "#ffffff"
