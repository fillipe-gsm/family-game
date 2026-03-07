from __future__ import annotations

from typing import TYPE_CHECKING

from bottle import request

from config import settings
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room
from family_game.views.utils import render

if TYPE_CHECKING:
    from bottle import Bottle


def group_room_question_view(
    web_app: Bottle, room_uuid: str, group_id: int, question_uuid: str
) -> None:
    room = Room.get_by_uuid_or_404(room_uuid)
    group = Group.get_by_id_or_404(group_id)
    group_room_score, _ = GroupRoomScore.get_or_create(
        room=room, group=group
    )  # if created, the score comes as zero
    question = Question.get_by_uuid_or_404(question_uuid)

    # In case this is coming from a redirect after a failed attempt
    is_invalid_answer = request.query.get("error", 0) == "1"
    answer_attempt = request.query.get("answer_attempt", "")

    question_group, _ = QuestionGroup.get_or_create(
        question=question, group=group
    )

    # TODO: The hint should appear only after a while in v2
    return render(
        web_app,
        "room_group_question.tpl",
        title=f"Sala: {room.name}",
        room=room,
        group=group,
        group_room_score=group_room_score,
        question=question,
        answered_correctly=question_group.answered_correctly,
        desired_score_per_room=settings.desired_score_per_room,
        is_invalid_answer=is_invalid_answer,
        answer_attempt=answer_attempt,
    )
