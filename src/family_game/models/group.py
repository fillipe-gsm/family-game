from __future__ import annotations

import peewee as pw
from bottle import abort

from family_game.models.base_model import BaseModel


class Group(BaseModel):
    name = pw.CharField()
    color = pw.FixedCharField(max_length=7)

    def __str__(self) -> str:
        return f"name={self.name}; color={self.color}"

    @staticmethod
    def get_by_id_or_404(group_id: str) -> Group:
        """Get a group by id or raise an 404 error"""
        try:
            return Group.get(Group.id == group_id)
        except Group.DoesNotExist:
            abort(404)
