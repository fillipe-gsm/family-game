import pytest
from bottle import HTTPError

from family_game.models.group import Group


def test_group(tmp_db):
    Group.create(name="white", color="#ffffff")

    assert Group.select().count() == 1, "one group should have been created"

    group = Group.select().first()
    assert group.name == "white"
    assert group.color == "#ffffff"


def test_get_group_by_id(tmp_db):
    group = Group.create(name="white", color="#ffffff")
    assert Group.get_by_id_or_404(group.id) == group


def test_get_group_by_id__non_existing_group(tmp_db):
    with pytest.raises(HTTPError):
        Group.get_by_id_or_404("non-existing-id")
