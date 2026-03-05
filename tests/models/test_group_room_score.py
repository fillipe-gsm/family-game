from config import settings
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.room import Room


def test_score_comes_as_zero(tmp_db):
    group = Group.create(name="black", color="#000000")
    room = Room.create(name="bathroom")

    group_room_score = GroupRoomScore.create(group=group, room=room)

    assert GroupRoomScore.select().count() == 1, (
        "sanity check: one group-room-score was created"
    )

    assert group_room_score.score == 0, "score starts as zero"


def test_room_is_beaten(tmp_db):
    group = Group.create(name="black", color="#000000")
    room = Room.create(name="bathroom")
    group_room_score = GroupRoomScore.create(
        group=group, room=room, score=settings.desired_score_per_room
    )

    assert group_room_score.room_is_beaten_by_group()


def test_room_is_not_beaten(tmp_db):
    group = Group.create(name="black", color="#000000")
    room = Room.create(name="bathroom")
    group_room_score = GroupRoomScore.create(
        group=group, room=room, score=settings.desired_score_per_room - 1
    )

    assert not group_room_score.room_is_beaten_by_group()


def test_increase_score(tmp_db):
    group = Group.create(name="black", color="#000000")
    room = Room.create(name="bathroom")
    group_room_score = GroupRoomScore.create(group=group, room=room)

    assert group_room_score.score == 0, "sanity check: starts as zero"
    group_room_score.increase_score()

    group_room_score_again = GroupRoomScore.get(group=group, room=room)
    assert group_room_score_again.score == 1, "score should be increased"
