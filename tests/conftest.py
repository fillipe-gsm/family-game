from collections.abc import Iterator

import peewee as pw
import pytest
from webtest import TestApp

from family_game.app import create_app
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room

TEST_DB = pw.SqliteDatabase(":memory:")
MODELS = (Group, Room, GroupRoomScore, Question, QuestionGroup)


@pytest.fixture
def tmp_db() -> Iterator[pw.SqliteDatabase]:
    TEST_DB.bind(MODELS)
    TEST_DB.connect()
    TEST_DB.create_tables(MODELS)

    yield TEST_DB

    TEST_DB.drop_tables(MODELS)
    TEST_DB.close()


@pytest.fixture
def tst_app() -> TestApp:
    app = create_app()
    return TestApp(app)
