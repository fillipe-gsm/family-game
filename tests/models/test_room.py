from uuid import UUID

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
