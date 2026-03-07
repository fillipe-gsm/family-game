from uuid import UUID

import pytest
from bottle import HTTPError

from config import settings
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.room import Room


def test_can_create_room(tmp_db):
    name = "bathroom"
    hint = "Where people make numbers"
    Room.create(name=name, hint=hint)

    assert Room.select().count() == 1, "one room should have been created"

    room = Room.select().first()
    assert room.name == name
    assert room.hint == hint


def test_room_has_uuid_by_default(tmp_db):
    room = Room.create(name="bathroom")

    assert isinstance(room.uuid, UUID)


def test_get_room_by_uuid(tmp_db):
    room = Room.create(name="bathroom")
    assert Room.get_by_uuid_or_404(room.uuid) == room


def test_get_room_by_uuid__non_existing(tmp_db):
    with pytest.raises(HTTPError):
        Room.get_by_uuid_or_404("non-existing-uuid")


def test_get_unbeated_rooms_by_group(tmp_db):
    room1 = Room.create(name="bedroom")
    room2 = Room.create(name="bathroom")
    room3 = Room.create(name="kitchen")

    group = Group.create(name="Black", color="#000000")

    GroupRoomScore.create(
        group=group, room=room1, score=settings.desired_score_per_room
    )  # `room1` has been beaten
    GroupRoomScore.create(
        group=group, room=room2, score=settings.desired_score_per_room - 1
    )  # `room2` has not been beaten
    # And `room3` doesn't even have a `GroupRoomScore` row, meaning unbeated as
    # well

    unbeated_rooms = set(Room.unbeated_rooms_by_group(group))
    assert unbeated_rooms == {room2, room3}, (
        "`room1` should be excluded as it has been beaten"
    )


def test_no_unbeated_rooms_by_group(tmp_db):
    room1 = Room.create(name="bedroom")
    room2 = Room.create(name="bathroom")
    room3 = Room.create(name="kitchen")

    group = Group.create(name="Black", color="#000000")

    for room in (room1, room2, room3):
        GroupRoomScore.create(
            group=group, room=room, score=settings.desired_score_per_room
        )

    unbeated_rooms = set(Room.unbeated_rooms_by_group(group))
    assert unbeated_rooms == set(), "no rooms are left unbeaten"


def test_get_absolute_url_qr_code(tmp_db, tst_app, tmp_path):
    room = Room.create(name="Bathroom")

    img = room.get_absolute_url_qr_code(tst_app.app)

    file_path = tmp_path / "image.png"
    img.save(file_path)

    # I cannot do much better than just checking the file has been created as
    # I cannot read the qr-code
    assert file_path.exists()
