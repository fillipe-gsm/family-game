from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import uuid4

import peewee as pw
from bottle import abort

from family_game.models.base_model import BaseModel
from family_game.models.room import Room

if TYPE_CHECKING:
    from family_game.models.group import Group


class Question(BaseModel):
    room = pw.ForeignKeyField(Room, backref="questions")
    title = pw.CharField(help_text="Question statement")
    answer = pw.CharField(help_text="Acceptable answer")
    hint = pw.TextField(help_text="Hint showing where the answer can be found")
    uuid = pw.UUIDField(unique=True, default=uuid4, index=True)

    def __str__(self) -> str:
        return f"Room: {self.room}, Title={self.title}"

    @staticmethod
    def get_by_uuid_or_404(question_uuid: str) -> Question | None:
        """Get a question by uuid or raise an 404 error"""
        try:
            return Question.get(Question.uuid == question_uuid)
        except Question.DoesNotExist:
            abort(404)

    @staticmethod
    def unanswered_questions(room: Room, group: Group):
        """
        Filter all questions that were not answered correctly yet in this room
        by a group
        """
        from family_game.models.question_group import QuestionGroup

        subquery = QuestionGroup.select(QuestionGroup.id).where(
            (QuestionGroup.question == Question.id)
            & (QuestionGroup.group == group)
            & (QuestionGroup.answered_correctly)
        )

        return Question.select().where(
            (Question.room == room) & (~pw.fn.EXISTS(subquery))
        )
