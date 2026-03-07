from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import peewee as pw
import qrcode
from bottle import abort

from config import settings
from family_game.models.base_model import BaseModel
from family_game.models.group import Group

if TYPE_CHECKING:
    from bottle import Bottle
    from qrcode.image.pil import PilImage


class Room(BaseModel):
    name = pw.CharField(unique=True)
    uuid = pw.UUIDField(unique=True, default=uuid4, index=True)
    hint = pw.TextField(
        null=True,
        help_text="A hint showing which room and where to find its QR code",
    )

    def __str__(self) -> str:
        return f"name={self.name}; uuid={self.uuid}"

    @staticmethod
    def get_by_uuid_or_404(room_uuid: str) -> Room | None:
        """Get a room by uuid or raise an 404 error"""
        try:
            return Room.get(Room.uuid == room_uuid)
        except Room.DoesNotExist:
            abort(404)

    @staticmethod
    def unbeated_rooms_by_group(group: Group) -> pw.ModelSelect:
        """Filter out all rooms that were beaten by a given group"""
        # Local import to prevent circular imports
        from family_game.models.group_room_score import GroupRoomScore

        subquery = GroupRoomScore.select(GroupRoomScore.id).where(
            (GroupRoomScore.room == Room.id)
            & (GroupRoomScore.group == group)
            & (GroupRoomScore.score >= settings.desired_score_per_room)
        )

        return Room.select().where(~pw.fn.EXISTS(subquery))

    def get_absolute_url_qr_code(
        self, web_app: Bottle, base_url: str = "http://192.168.1.15:8080"
    ) -> PilImage:
        """Pick the main app and create a qr-code with the room url"""

        room_url = web_app.get_url("room", room_uuid=self.uuid)
        full_url = f"{base_url}/{room_url}"

        return qrcode.make(full_url)
