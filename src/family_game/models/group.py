import peewee as pw

from family_game.models.base_model import BaseModel


class Group(BaseModel):
    name = pw.CharField()
    color = pw.FixedCharField(max_length=7)

    def __str__(self) -> str:
        return f"name={self.name}; color={self.color}"
