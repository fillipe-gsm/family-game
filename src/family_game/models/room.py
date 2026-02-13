from __future__ import annotations

from uuid import uuid4

import peewee as pw
from bottle import abort

from family_game.models.base_model import BaseModel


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
    def get_by_uuid_or_404(room_uuid: str) -> Room:
        """Get a room by uuid or raise an 404 error"""
        try:
            return Room.get(Room.uuid == room_uuid)
        except Room.DoesNotExist:
            abort(404)
