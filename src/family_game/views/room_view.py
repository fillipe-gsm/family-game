from __future__ import annotations

from typing import TYPE_CHECKING

from family_game.models.group import Group
from family_game.models.room import Room
from family_game.views.utils import render

if TYPE_CHECKING:
    from bottle import Bottle


def room_view(web_app: Bottle, room_uuid: str) -> None:
    groups = Group.select()
    no_groups = groups.count() == 0

    room = Room.get_by_uuid_or_404(room_uuid)

    return render(
        web_app,
        "room.tpl",
        title=room.name,
        groups=groups,
        no_groups=no_groups,
        room=room,
    )
