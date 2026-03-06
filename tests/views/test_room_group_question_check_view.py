"""Test the view when submitting a possible response for a question"""

from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room


def _build_question(
    room: Room, title: str, answer: str, hint: str = ""
) -> Question:
    return Question.create(room=room, title=title, answer=answer, hint=hint)


def test_wrong_answer(tmp_db, tst_app):
    """
    If the user submits a wrong answer, it redirects to the same page
    indicating the previous answer was incorrect.
    """
    room = Room.create(name="Bedroom")
    group = Group.create(name="Red", color="#ff0000")
    question = _build_question(
        room=room, title="The shirts are separated by what?", answer="color"
    )

    url = tst_app.app.get_url(
        "room_group_question",
        room_uuid=room.uuid,
        group_id=group.id,
        question_uuid=question.uuid,
    )
    response_get = tst_app.get(url)
    assert response_get.form is not None, "sanity check: we have a form"

    wrong_answer = "shape"
    response_get.form["answer"] = wrong_answer
    response_post = response_get.form.submit()

    assert response_post.status_code == 302, (
        "sanity check: redirect to question again"
    )
    redirected_response = response_post.follow()
    html_response = redirected_response.html

    question_title_div = html_response.find(class_="question-title")
    assert question.title in question_title_div.text, (
        "we should be back at the same question"
    )

    answer_input = html_response.find(class_="input--text")
    assert "invalid" in answer_input.get("class"), (
        "should have an `invalid` class"
    )
    assert answer_input.get("value") == wrong_answer, (
        "should have value of the last attempt"
    )


def test_correct_answer(tmp_db, tst_app):
    """
    If the user submits a correct answer, it to a page saying the answer was
    correct. Also, the score should be increased in this room for this group.
    """
    room = Room.create(name="Bedroom")
    group = Group.create(name="Red", color="#ff0000")

    answer = "color"
    question = _build_question(
        room=room, title="The shirts are separated by what?", answer=answer
    )

    url = tst_app.app.get_url(
        "room_group_question",
        room_uuid=room.uuid,
        group_id=group.id,
        question_uuid=question.uuid,
    )
    response_get = tst_app.get(url)
    assert response_get.form is not None, "sanity check: we have a form"

    response_get.form["answer"] = answer
    response_post = response_get.form.submit()

    assert response_post.status_code == 302, (
        "sanity check: redirect to question again"
    )
    redirected_response = response_post.follow()

    assert "Resposta correta" in redirected_response
    assert answer in redirected_response

    assert QuestionGroup.get(
        question=question, group=group
    ).answered_correctly, "question is answered correctly now"
    assert GroupRoomScore.get(group=group, room=room).score == 1, (
        "plus one for score"
    )
