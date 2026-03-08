from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlencode

from bottle import redirect, request

from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room

if TYPE_CHECKING:
    from bottle import Bottle


def group_room_question_check_view(
    web_app: Bottle, room_uuid: str, group_id: int, question_uuid: str
) -> None:
    question: Question = Question.get_by_uuid_or_404(question_uuid)
    user_answer = request.forms.answer

    if not _check_answer(question.answer, user_answer):
        # In case of wrong answer, redirect pointing it had an error
        query_params = {"error": 1, "answer_attempt": user_answer}
        encoded_query_params = urlencode(query_params)
        question_url = web_app.get_url(
            "room_group_question",
            room_uuid=room_uuid,
            group_id=group_id,
            question_uuid=question_uuid,
        )
        redirect(question_url + f"?{encoded_query_params}")

    # Answer is correct, so increase the score and mark the question as
    # answered correctly
    room: Room = Room.get_by_uuid_or_404(room_uuid)
    group: Group = Group.get_by_id_or_404(group_id)

    question_group, _ = QuestionGroup.get_or_create(
        question=question, group=group
    )
    question_group.mark_as_completed()

    group_room_score, _ = GroupRoomScore.get_or_create(room=room, group=group)
    # FIXME: Alright, I just noticed that this information is redundant as I
    # should query the score from `QuestionGroup`, so I'll need to remain this
    # info anyway
    # Also, this is required as apparently, if I can simply resend the POST
    # request, I can increase the score in double
    group_room_score.score = QuestionGroup.group_score(group)
    group_room_score.save()

    query_params = {"error": 0, "answer_attempt": user_answer}
    encoded_query_params = urlencode(query_params)
    question_url = web_app.get_url(
        "room_group_question",
        room_uuid=room_uuid,
        group_id=group_id,
        question_uuid=question_uuid,
    )
    redirect(question_url + f"?{encoded_query_params}")


def _check_answer(correct_answer: str, user_answer: str) -> bool:
    """Check if the provided answer is correct or correct enough"""
    handled_user_answer = user_answer.lower().strip()
    return correct_answer.lower() == handled_user_answer
