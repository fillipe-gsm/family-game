from uuid import UUID

import pytest
from bottle import HTTPError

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
