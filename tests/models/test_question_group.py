import pytest

from family_game.models.group import Group
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room


@pytest.fixture
def question(tmp_db):
    room = Room.create(name="bathroom")
    title = "How many tiles are in the floor?"
    answer = "25"
    hint = "Count the number of tiles, stupid"

    return Question.create(room=room, title=title, answer=answer, hint=hint)


def _build_question(
    room: Room, title: str, answer: str, hint: str = ""
) -> Question:
    return Question(room=room, title=title, answer=answer, hint=hint)


def test_question_group_defaults(tmp_db, question):
    group = Group.create(name="White", color="#ffffff")

    question_group = QuestionGroup.create(question=question, group=group)

    assert not question_group.answered_correctly, (
        "should come False by default"
    )


def test_mark_as_completed(tmp_db, question):
    group = Group.create(name="White", color="#ffffff")
    question_group = QuestionGroup.create(question=question, group=group)

    assert not question_group.answered_correctly, (
        "sanity check: stats as not answered by default"
    )

    question_group.mark_as_completed()

    question_group_again, _ = QuestionGroup.get_or_create(
        question=question, group=group
    )
    assert question_group_again.answered_correctly, "should be completed now"


def test_get_score__zero_by_default(tmp_db):
    group = Group.create(name="White", color="#ffffff")
    assert QuestionGroup.group_score(group) == 0


def test_get_score(tmp_db):
    group = Group.create(name="White", color="#ffffff")
    room = Room.create(name="Bathroom")

    questions = [
        _build_question(room, title=f"question_{i}", answer=f"answer_{i}")
        for i in range(5)
    ]
    Question.bulk_create(questions)
    db_questions = list(Question.select())

    QuestionGroup.create(
        question=db_questions[0], group=group, answered_correctly=True
    )
    QuestionGroup.create(
        question=db_questions[1], group=group, answered_correctly=True
    )
    QuestionGroup.create(
        question=db_questions[2], group=group, answered_correctly=False
    )
    QuestionGroup.create(
        question=db_questions[3], group=group, answered_correctly=True
    )
    QuestionGroup.create(
        question=db_questions[4], group=group, answered_correctly=False
    )

    assert QuestionGroup.group_score(group) == 3, (
        "3 questions were answered correctly"
    )
