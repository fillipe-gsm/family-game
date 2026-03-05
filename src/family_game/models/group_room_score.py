import peewee as pw

from config import settings
from family_game.models.base_model import BaseModel
from family_game.models.group import Group
from family_game.models.room import Room


class GroupRoomScore(BaseModel):
    """Store the current score for a given group in a given room

    This is always initialized as zero for all pairs of groups,rooms.
    """

    group = pw.ForeignKeyField(Group, backref="group_scores")
    room = pw.ForeignKeyField(Room)
    score = pw.IntegerField(default=0)

    def __str__(self) -> str:
        return f"Group: {self.group}, Room: {self.room}, Score: {self.score}"

    def room_is_beaten_by_group(self) -> bool:
        return self.score >= settings.desired_score_per_room

    def increase_score(self) -> None:
        self.score += 1
        self.save()
