from config import settings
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

    win_alert_container = response.html.find(class_="win-alert")
    assert win_alert_container is None, (
        "sanity check: we have no congratulations container"
    )


def test_group_has_won(tmp_db, tst_app):
    """"""
    group = Group.create(name="white", color="#ffffff")

    rooms = [
        Room(name=f"room {i}") for i in range(settings.desired_rooms_to_win)
    ]
    Room.bulk_create(rooms)

    # I have to query the created rooms as the `rooms` object do not have
    # proper ids
    created_rooms = Room.select()
    group_room_scores = [
        GroupRoomScore(
            group=group, room=room, score=settings.desired_score_per_room
        )
        for room in created_rooms
    ]
    GroupRoomScore.bulk_create(group_room_scores)

    # When loading the page, since the group has beaten the required number of
    # rooms, it should see a winning message
    response = tst_app.get(f"/group/{group.id}")

    win_alert_container = response.html.find(class_="win-alert")
    assert win_alert_container, (
        "sanity check: we have a congratulations container"
    )
    assert group.name in win_alert_container.text


def test_group_has_no_score(tmp_db, tst_app):
    group = Group.create(name="yyyyyyy_white_yyyyyyy", color="#ffffff")
    # room = Room.create(name="Bathroom")

    url = tst_app.app.get_url("group", group_id=group.id)
    response = tst_app.get(url)

    assert f"Grupo {group.name} ainda não venceu nenhuma sala" in response
