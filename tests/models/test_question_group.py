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
