from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.room import Room


def test_group_solved_some_rooms(tmp_db, tst_app):
    group = Group.create(name="yyyyyyy_white_yyyyyyy", color="#ffffff")
    group2 = Group.create(name="zzzzzzzz_other_group_zzzzzz", color="#893098")

    room1 = Room.create(name="Bathroom")
    room2 = Room.create(name="Kitchen")
    room3 = Room.create(name="Living room")

    group_room1_score = GroupRoomScore.create(group=group, room=room1, score=1)
    group_room2_score = GroupRoomScore.create(group=group, room=room2, score=5)
    GroupRoomScore.create(group=group, room=room3, score=0)

    # Create another group to make sure it does not mess with `group`
    GroupRoomScore.create(group=group2, room=room3, score=4)

    response = tst_app.get(f"/group/{group.id}")

    assert group.name in response
    assert group2.name not in response, "no info about other groups"

    assert room1.name in response
    assert room2.name in response
    assert room3.name not in response, "room with zero score does not appear"

    assert str(group_room1_score.score) in response
    assert str(group_room2_score.score) in response
