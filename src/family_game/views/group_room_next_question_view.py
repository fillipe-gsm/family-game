from __future__ import annotations

from random import choice
from typing import TYPE_CHECKING

from bottle import redirect

from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.room import Room

if TYPE_CHECKING:
    from bottle import Bottle


def group_room_next_question_view(
    web_app: Bottle, room_uuid: str, group_id: int
) -> None:
    room: Room = Room.get_by_uuid_or_404(room_uuid)
    group: Group = Group.get_by_id_or_404(group_id)
    group_room_score, _ = GroupRoomScore.get_or_create(room=room, group=group)

    # If room has been beaten, just forward to next one
    if group_room_score.room_is_beaten_by_group():
        next_room_url = web_app.get_url(
            "group_next_room", group_id=group.id, room_uuid=room.uuid
        )
        redirect(next_room_url)

    # In case there are no unanswered questions but the room hasn't been
    # beaten, it means there are not enough questions, so I must raise an
    # exception
    unanswered_questions = Question.unanswered_questions(room, group)
    if unanswered_questions.count() == 0:
        raise ValueError("Unbeated room but no questions left")

    unanswered_question = choice(unanswered_questions)
    question_url = web_app.get_url(
        "room_group_question",
        room_uuid=room_uuid,
        group_id=group_id,
        question_uuid=unanswered_question.uuid,
    )
    redirect(question_url)
