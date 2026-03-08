import peewee as pw

from family_game.models.base_model import BaseModel
from family_game.models.group import Group
from family_game.models.question import Question


class QuestionGroup(BaseModel):
    """Stores whether a group answered a question correctly"""

    question = pw.ForeignKeyField(Question)
    group = pw.ForeignKeyField(Group)
    answered_correctly = pw.BooleanField(default=False)

    def __str__(self) -> str:
        return (
            f"Question: {self.question}, Group: {self.group}, "
            f"Answered correctly? {self.answered_correctly}"
        )

    def mark_as_completed(self) -> None:
        self.answered_correctly = True
        self.save()

    @staticmethod
    def group_score(group: Group) -> int:
        result = (
            QuestionGroup
            .select(pw.fn.SUM(QuestionGroup.answered_correctly))
            .where(QuestionGroup.group == group)
            .scalar()
        )

        return result or 0
