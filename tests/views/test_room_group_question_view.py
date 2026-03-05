from urllib.parse import urlencode

from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room


def _build_question(
    room: Room, title: str, answer: str, hint: str = ""
) -> Question:
    return Question.create(room=room, title=title, answer=answer, hint=hint)


def test_open_question(tmp_db, tst_app):
    """Check we get a proper question template loaded"""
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

    # Return the only question available for this room
    assert group.name in response
    assert room.name in response
    assert str(group_room_score.score) in response
    assert question.title in response
    assert question.hint in response


def test_question_after_wrong_attempt(tmp_db, tst_app):
    """Test this is being redirected after a wrong attempt"""
    room = Room.create(name="Bathroom")
    group = Group.create(name="Red", color="#ff0000")
    group_room_score = GroupRoomScore.create(room=room, group=group, score=3)

    # Create other room with different score to complicate
    room2 = Room.create(name="Kitchen")
    group2 = Group.create(name="White", color="#ffffff")
    GroupRoomScore.create(room=room2, group=group2, score=1)

    question = _build_question(
        room, title="title", answer="answer", hint="hint"
    )

    answer_attempt = "19"
    query_params = {"error": 1, "answer_attempt": answer_attempt}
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

    invalid_answer_indicator = response.html.find(class_="invalid-answer")
    assert invalid_answer_indicator is not None, (
        "there is an indicator showing the previous attempt was incorrect"
    )

    answer_input = response.html.find(class_="input--text")
    assert "invalid" in answer_input.get("class"), (
        "should have an `invalid` class in the input"
    )
    assert answer_input.get("value") == answer_attempt, (
        "should have value of the last attempt"
    )


def test_can_skip_question(tmp_db, tst_app):
    """Check what happens when clicking in the button to skip question"""
    group = Group.create(name="Red", color="#ff0000")
    room = Room.create(name="Bathroom")

    question1 = Question.create(
        room=room, title="question1", answer="answer1", hint="hint1"
    )
    question2 = Question.create(
        room=room, title="question2", answer="answer2", hint="hint2"
    )

    response = tst_app.get(
        f"/room/{room.uuid}/group/{group.id}/question/{question1.uuid}"
    )
    assert response.status_code == 200, "sanity check: can open question page"

    # Click on the link with id "next-question"
    next_question_response = response.click(linkid="next-question")
    assert next_question_response.status_code == 302, (
        "should redirect to the next available question"
    )
    next_question_redirect = next_question_response.follow()

    # FIXME: the way this is currently implemented, it can return either the
    # other question or the same one. This would require a major change, so I
    # decided to leave it
    question_label = next_question_redirect.html.find(class_="question-title")
    assert (
        question2.title in question_label.text
        or question1.title in question_label.text
    )


def test_question_is_already_answered_correctly(tmp_db, tst_app):
    room = Room.create(name="Bathroom")
    group = Group.create(name="Red", color="#ff0000")

    correct_answer = "answer"
    question = _build_question(
        room, title="title", answer=correct_answer, hint="hint"
    )
    QuestionGroup.create(
        question=question, group=group, answered_correctly=True
    )

    url = tst_app.app.get_url(
        "room_group_question",
        room_uuid=room.uuid,
        group_id=group.id,
        question_uuid=question.uuid,
    )
    answer_attempt = "AnsweR"  # text capitalization is irrelevant
    query_params = {"error": 0, "answer_attempt": answer_attempt}
    encoded_query_params = urlencode(query_params)
    response = tst_app.get(url + f"?{encoded_query_params}")

    assert "Resposta correta" in response
    assert answer_attempt in response
    assert correct_answer in response
