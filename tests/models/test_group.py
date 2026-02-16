import pytest
from bottle import HTTPError

from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.room import Room


def test_group(tmp_db):
    Group.create(name="white", color="#ffffff")

    assert Group.select().count() == 1, "one group should have been created"

    group = Group.select().first()
    assert group.name == "white"
    assert group.color == "#ffffff"


def test_get_group_by_id(tmp_db):
    group = Group.create(name="white", color="#ffffff")
    assert Group.get_by_id_or_404(group.id) == group


def test_get_group_by_id__non_existing_group(tmp_db):
    with pytest.raises(HTTPError):
        Group.get_by_id_or_404("non-existing-id")


def test_get_on_going_group_scores(tmp_db):
    group = Group.create(name="white", color="#ffffff")

    room1 = Room.create(name="Bathroom")
    room2 = Room.create(name="Kitchen")
    room3 = Room.create(name="Living room")

    group_room1_score = GroupRoomScore.create(group=group, room=room1, score=1)
    group_room2_score = GroupRoomScore.create(group=group, room=room2, score=5)
    group_room3_score = GroupRoomScore.create(group=group, room=room3, score=0)

    on_going_group_scores = set(group.on_going_group_scores())

    assert on_going_group_scores == {group_room1_score, group_room2_score}, (
        "Group room score with score 0 should not be selected"
    )
