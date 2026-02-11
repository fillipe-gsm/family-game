from uuid import uuid4

import peewee as pw

from family_game.models.base_model import BaseModel
from family_game.models.room import Room


class Question(BaseModel):
    room = pw.ForeignKeyField(Room, backref="questions")
    title = pw.CharField(help_text="Question statement")
    answer = pw.CharField(help_text="Acceptable answer")
    hint = pw.TextField(help_text="Hint showing where the answer can be found")
    uuid = pw.UUIDField(unique=True, default=uuid4)

    def __str__(self) -> str:
        return f"Room: {self.room}, Title={self.title}"
