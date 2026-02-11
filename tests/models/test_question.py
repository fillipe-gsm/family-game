from uuid import UUID

from family_game.models.question import Question
from family_game.models.room import Room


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
