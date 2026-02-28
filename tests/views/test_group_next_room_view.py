import pytest
from webtest import AppError

from config import settings
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.room import Room


def _build_question(room: Room) -> Question:
    title = "How many tiles are in the floor?"
    answer = "25"
    hint = "Count the number of tiles, stupid"
    return Question.create(room=room, title=title, answer=answer, hint=hint)


def test_show_next_room_view(tmp_db, tst_app):
    group = Group.create(name="White", color="#ffffff")
    room = Room.create(name="Bedroom")
    GroupRoomScore.create(
        group=group, room=room, score=settings.desired_score_per_room
    )  # assume current room has been beaten with appropriate score
    next_room = Room.create(name="Bathroom", hint="Where people pee")

    url = tst_app.app.get_url(
        "group_next_room", room_uuid=room.uuid, group_id=group.id
    )
    response = tst_app.get(url)

    assert response.html.title.text == f"Sala vencida: {room.name}"
    assert group.name in response
    assert room.name in response

    next_room_hint_container = response.html.find("div", class_="hint__body")
    assert next_room.hint in next_room_hint_container.text


def test_redirect_when_room_has_not_been_beaten(tmp_db, tst_app):
    group = Group.create(name="White", color="#ffffff")
    room = Room.create(name="Bedroom")
    GroupRoomScore.create(
        group=group, room=room, score=settings.desired_score_per_room - 1
    )  # room has incomplete score yet
    question = _build_question(room)

    url = tst_app.app.get_url(
        "group_next_room", room_uuid=room.uuid, group_id=group.id
    )
    response = tst_app.get(url)

    assert response.status_code == 302, (
        "sanity check: it redirects to getting a next question"
    )

    redirected_response = response.follow().follow()

    # Check that `question` is returned
    question_tag = redirected_response.html.find(
        "label", class_="question-title"
    )
    assert question.title in question_tag.text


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

    url = tst_app.app.get_url(
        "group_next_room", room_uuid=created_rooms[0].uuid, group_id=group.id
    )
    response = tst_app.get(url)
    assert response.status_code == 302, "sanity check: got redirected"

    # In case the current group has beaten all required rooms, it should
    # redirect to the `group` view
    redirected_response = response.follow()

    assert redirected_response.html.title.text == group.name
    assert redirected_response.html.find(class_="win-alert") is not None, (
        "should see container of group winning"
    )


def test_all_rooms_are_beaten(tmp_db, tst_app):
    """"""
    group = Group.create(name="white", color="#ffffff")

    # Create not enough rooms to win the game
    rooms = [
        Room(name=f"room {i}")
        for i in range(settings.desired_rooms_to_win - 1)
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

    url = tst_app.app.get_url(
        "group_next_room", room_uuid=created_rooms[0].uuid, group_id=group.id
    )

    # Since we get to a point where the group didn't beat enough rooms and
    # there are no remaining ones, an error should be raised
    with pytest.raises(AppError):
        tst_app.get(url, status=500)
