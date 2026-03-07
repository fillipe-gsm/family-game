from __future__ import annotations

from random import choice
from typing import TYPE_CHECKING

from bottle import redirect

from config import settings
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.room import Room
from family_game.views.utils import render

if TYPE_CHECKING:
    from bottle import Bottle


def group_next_room_view(
    web_app: Bottle, room_uuid: str, group_id: int
) -> None:
    room: Room = Room.get_by_uuid_or_404(room_uuid)
    group: Group = Group.get_by_id_or_404(group_id)

    if group.has_won():
        group_url = web_app.get_url("group", group_id=group.id)
        redirect(group_url)

    group_room_score, _ = GroupRoomScore.get_or_create(room=room, group=group)

    # If the current room is still on-going, just redirect to a random
    # question in it
    if not group_room_score.room_is_beaten_by_group():
        next_question_url = web_app.get_url(
            "room_group_next_question",
            room_uuid=room_uuid,
            group_id=group_id,
        )
        redirect(next_question_url)

    unbeated_rooms = Room.unbeated_rooms_by_group(group)
    if not unbeated_rooms:
        # If there are no unbeated rooms and the group did not win as
        # checked before, this means I have a mismatch in the number of
        # rooms and the desired number of rooms. I'll just raise an error
        # in this case
        raise ValueError("Mismatch in existing and target number of rooms")

    unbeated_room = choice(unbeated_rooms)
    return render(
        web_app,
        "room_is_beaten_by_group.tpl",
        title=f"Sala vencida: {room.name}",
        room=room,
        group=group,
        group_room_score=group_room_score,
        desired_score_per_room=settings.desired_score_per_room,
        next_room=unbeated_room,
    )
