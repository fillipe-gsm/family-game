import pytest
from webtest import AppError

from config import settings
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room


@pytest.fixture
def build_questions(tmp_db):
    room = Room.create(name="bathroom")

    title = "How many tiles are in the floor?"
    answer = "25"
    hint = "Count the number of tiles, stupid"
    question1 = Question.create(
        room=room, title=title, answer=answer, hint=hint
    )

    title = "How many flush options are there?"
    answer = "2"
    hint = "Look for the toilet, stupid"
    question2 = Question.create(
        room=room, title=title, answer=answer, hint=hint
    )

    return room, [question1, question2]


def _build_question(
    room: Room, title: str, answer: str, hint: str = ""
) -> Question:
    return Question.create(room=room, title=title, answer=answer, hint=hint)


def test_can_choose_a_random_question(tmp_db, tst_app, build_questions):
    room, (question1, question2) = build_questions
    group = Group.create(name="White", color="#ffffff")

    url = tst_app.app.get_url(
        "room_group_next_question", room_uuid=room.uuid, group_id=group.id
    )
    # Here, no question has been answered correctly yet, so any can be selected
    response = tst_app.get(url)

    assert response.status_code == 302, "should redirect correctly"

    redirected_response = response.follow()

    assert redirected_response.status_code == 200, (
        "should open a question page"
    )
    assert redirected_response.html.title.text == f"Sala: {room.name}"

    # Check that any of the questions appear
    question_tag = redirected_response.html.find(
        "label", class_="question-title"
    )
    assert any(
        question.title in question_tag.text
        for question in (question1, question2)
    ), "Any of the questions can be returned"


def test_must_choose_only_unanswered_question(
    tmp_db, tst_app, build_questions
):
    room, (question1, question2) = build_questions
    group = Group.create(name="White", color="#ffffff")
    # Assume question1 was answered correctly
    QuestionGroup.create(
        question=question1, group=group, answered_correctly=True
    )

    url = tst_app.app.get_url(
        "room_group_next_question", room_uuid=room.uuid, group_id=group.id
    )
    # Here, no question has been answered correctly yet, so any can be selected
    response = tst_app.get(url)
    assert response.status_code == 302, (
        "sanity check: should redirect correctly"
    )

    redirected_response = response.follow()
    assert redirected_response.html.title.text == f"Sala: {room.name}", (
        "sanity check: return a question for the specific room"
    )

    # Check that `question2` is always returned
    question_tag = redirected_response.html.find(
        "label", class_="question-title"
    )
    assert question2.title in question_tag.text


def test_room_has_been_beaten(tmp_db, tst_app):
    group = Group.create(name="White", color="#ffffff")

    room = Room.create(name="Bathroom")
    next_room = Room.create(name="Bedroom", hint="sleep")

    GroupRoomScore.create(
        group=group, room=room, score=settings.desired_score_per_room
    )  # assume desired score has been achieved

    # In that case, it should forward to the next room url
    url = tst_app.app.get_url(
        "room_group_next_question", room_uuid=room.uuid, group_id=group.id
    )
    response = tst_app.get(url)
    assert response.status_code == 302, (
        "sanity check: should redirect to next room url"
    )

    redirected_response = response.follow()

    assert redirected_response.html.title.text == f"Sala vencida: {room.name}"

    # Also check that the hint to the only next room available is shown
    hint_container = redirected_response.html.find(class_="hint")
    assert hint_container is not None
    assert next_room.hint in hint_container.text


def test_no_unanswered_questions_left(tmp_db, tst_app):
    """
    If the room has not been beaten but no questions are left, check it raises
    an exception
    """
    room = Room.create(name="Bathroom")

    group = Group.create(name="Red", color="#ff0000")

    # Create not enough questions, all correctly answered
    for i in range(settings.desired_score_per_room - 1):
        question = _build_question(
            room=room, title=f"question_{i}", answer=f"answer_{i}"
        )
        QuestionGroup.create(
            question=question, group=group, answered_correctly=True
        )

    # In that case, with no unanswered questions in this room, it should
    # redirect to finding the next room
    url = tst_app.app.get_url(
        "room_group_next_question", room_uuid=room.uuid, group_id=group.id
    )
    with pytest.raises(AppError):
        tst_app.get(url, status=500)
