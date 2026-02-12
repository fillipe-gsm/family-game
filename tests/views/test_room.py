from family_game.models.group import Group
from family_game.models.room import Room


def test_page_has_room_name(tmp_db, tst_app):
    room = Room.create(name="Bathroom")
    response = tst_app.get(f"/room/{room.uuid}")

    assert room.name in response, "page has room name in it"


def test_invalid_room_uuid(tmp_db, tst_app):
    response = tst_app.get("/room/non-existing-room-uuid", status=404)

    assert response.status_code == 404, "no room uuid should mean 404 response"


# TODO: include the url to open a new question for a given group as well later
def test_response_list_existing_groups(tmp_db, tst_app):
    group_red = Group.create(name="Red", color="#ff0000")
    group_blue = Group.create(name="Blue", color="#0000ff")
    group_green = Group.create(name="Green", color="#008000")

    room = Room.create(name="Bathroom")

    response = tst_app.get(f"/room/{room.uuid}")

    for group in (group_red, group_blue, group_green):
        assert group.name in response, "group name should be in response"
        assert group.color in response, "group color should be in response"


def test_response_when_no_groups_exist(tmp_db, tst_app):
    room = Room.create(name="Bathroom")

    response = tst_app.get(f"/room/{room.uuid}")

    assert "Nenhum grupo disponível" in response, "no groups exist"
