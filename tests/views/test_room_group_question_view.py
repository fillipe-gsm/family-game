from urllib.parse import urlencode

from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.room import Room


def test_open_question(tmp_db, tst_app):
    room = Room.create(name="Bathroom")
    group = Group.create(name="Red", color="#ff0000")
    group_room_score = GroupRoomScore.create(room=room, group=group, score=3)

    # Create other room with different score to complicate
    room2 = Room.create(name="Kitchen")
    group2 = Group.create(name="White", color="#ffffff")
    GroupRoomScore.create(room=room2, group=group2, score=1)

    title = "How many tiles are in the floor?"
    question = Question.create(room=room, title=title, answer="25", hint="pee")

    response = tst_app.get(
        f"/room/{room.uuid}/group/{group.id}/question/{question.uuid}"
    )

    assert group.name in response
    assert room.name in response
    assert str(group_room_score.score) in response
    assert question.title in response
    assert question.hint in response


def test_question_after_wrong_attempt(tmp_db, tst_app):
    room = Room.create(name="Bathroom")
    group = Group.create(name="Red", color="#ff0000")
    group_room_score = GroupRoomScore.create(room=room, group=group, score=3)

    # Create other room with different score to complicate
    room2 = Room.create(name="Kitchen")
    group2 = Group.create(name="White", color="#ffffff")
    GroupRoomScore.create(room=room2, group=group2, score=1)

    title = "How many tiles are in the floor?"
    question = Question.create(room=room, title=title, answer="25", hint="pee")

    query_params = {"error": 1, "answer_attempt": "19"}
    encoded_query_params = urlencode(query_params)

    response = tst_app.get(
        f"/room/{room.uuid}/group/{group.id}/question/{question.uuid}"
        f"?{encoded_query_params}"
    )

    assert group.name in response
    assert room.name in response
    assert str(group_room_score.score) in response
    assert question.title in response
    assert question.hint in response

    # TODO: query for a span with `invalid-answer` class and check it exists
    __import__("ipdb").set_trace()
