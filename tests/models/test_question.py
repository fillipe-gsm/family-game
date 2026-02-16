from uuid import UUID

import pytest
from bottle import HTTPError

from family_game.models.group import Group
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room


@pytest.fixture
def questions(tmp_db):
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


def test_can_create_question(tmp_db):
    room = Room.create(name="bathroom")
    title = "How many tiles are in the floor?"
    answer = "25"
    hint = "Count the number of tiles, stupid"

    Question.create(room=room, title=title, answer=answer, hint=hint)

    assert Question.select().count() == 1, (
        "sanity check: one question was created"
    )

    question = Question.select().first()
    assert question.room == room
    assert question.title == title
    assert question.answer == answer
    assert question.hint == hint
    assert isinstance(question.uuid, UUID)


def test_get_room_by_uuid(tmp_db):
    room = Room.create(name="bathroom")
    title = "How many tiles are in the floor?"
    answer = "25"
    hint = "Count the number of tiles, stupid"

    question = Question.create(
        room=room, title=title, answer=answer, hint=hint
    )

    assert Question.get_by_uuid_or_404(question.uuid) == question


def test_get_room_by_uuid__non_existing(tmp_db):
    with pytest.raises(HTTPError):
        Question.get_by_uuid_or_404("non-existing-uuid")


def test_unanswered_questions__all_rows_exist(tmp_db, questions):
    room, (question1, question2) = questions

    group = Group.create(name="White", color="#ffffff")
    QuestionGroup.create(
        question=question1, group=group, answered_correctly=True
    )
    QuestionGroup.create(
        question=question2, group=group, answered_correctly=False
    )

    unanswered_questions = set(Question.unanswered_questions(room, group))

    assert unanswered_questions == {question2}, (
        "only question2 hasn't been answered"
    )


def test_unanswered_questions__no_rows_exist(tmp_db, questions):
    room, (question1, question2) = questions
    group = Group.create(name="White", color="#ffffff")

    unanswered_questions = set(Question.unanswered_questions(room, group))

    # No `QuestionGroup` row exist, so both questions are allowed
    assert unanswered_questions == {question1, question2}
