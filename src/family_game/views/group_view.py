from __future__ import annotations

from typing import TYPE_CHECKING

from config import settings
from family_game.models.group import Group
from family_game.views.utils import render

if TYPE_CHECKING:
    from bottle import Bottle


def group_view(web_app: Bottle, group_id: int) -> None:
    group: Group = Group.get_by_id_or_404(group_id)

    return render(
        web_app,
        "group.tpl",
        title=group.name,
        group=group,
        group_scores=group.on_going_group_scores(),
        desired_score_per_room=settings.desired_score_per_room,
    )
