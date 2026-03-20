from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

from bottle import (
    TEMPLATE_PATH,
    Bottle,
    hook,
    static_file,
    template,
)
from waitress import serve

from config import settings
from family_game.models.base_model import db
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room
from family_game.views.group_next_room_view import group_next_room_view
from family_game.views.group_room_next_question_view import (
    group_room_next_question_view,
)
from family_game.views.group_room_question_check_view import (
    group_room_question_check_view,
)
from family_game.views.group_room_question_view import group_room_question_view
from family_game.views.group_view import group_view
from family_game.views.room_view import room_view

if TYPE_CHECKING:
    from bottle import HTTPError

logger = logging.getLogger("waitress")

BASE_DIR = Path(__file__).parent
# Append the path where the templates are
TEMPLATE_PATH.append(str(BASE_DIR / "templates"))


def init_db() -> None:
    db.init(settings.database_name)
    db.create_tables(
        [
            Group,
            GroupRoomScore,
            Question,
            QuestionGroup,
            Room,
        ]
    )


def create_app() -> Bottle:
    app = Bottle()

    @hook("before_request")
    def _connect_db():
        db.connect()

    @hook("after_request")
    def _close_db():
        if not db.is_closed():
            db.close()

    @app.route("/static/<filepath:path>")
    def server_static(filepath: str):
        """Route to serve static content"""
        return static_file(filepath, root=str(BASE_DIR / "static"))

    @app.error(404)
    def error404(error: HTTPError):
        """Generic page when trying to reach something that does not exist"""
        return template("error404.tpl")

    @app.route("/group/<group_id:int>", name="group")
    def group_route(group_id: int):
        return group_view(app, group_id)

    @app.route("/room/<room_uuid>", name="room")
    def room_route(room_uuid: str):
        return room_view(app, room_uuid)

    @app.get(
        "/room/<room_uuid>/group/<group_id:int>/question/<question_uuid>",
        name="room_group_question",
    )
    def group_room_question(room_uuid: str, group_id: int, question_uuid: str):
        return group_room_question_view(
            app, room_uuid, group_id, question_uuid
        )

    @app.post(
        "/room/<room_uuid>/group/<group_id:int>/question/<question_uuid>",
        name="room_group_question_check",
    )
    def group_room_question_check(
        room_uuid: str, group_id: int, question_uuid: str
    ):
        return group_room_question_check_view(
            app, room_uuid, group_id, question_uuid
        )

    @app.get(
        "/room/<room_uuid>/group/<group_id:int>/next-question",
        name="room_group_next_question",
    )
    def group_room_next_question(room_uuid: str, group_id: int):
        """
        This route picks, for a given group and room, all unanswered questions
        and return a random one.
        Notice later it simply redirects to the `room_group_question` route.
        """
        return group_room_next_question_view(app, room_uuid, group_id)

    @app.get(
        "/room/<room_uuid>/group/<group_id:int>/next-room",
        name="group_next_room",
    )
    def group_next_room(room_uuid: str, group_id: int):
        """Return view with next room

        Check if a room has been beaten (the score is equal to the required).
        If so, return the view showing a hint to a next unbeated room.
        Otherwise, redirect to a next question
        """
        return group_next_room_view(app, room_uuid, group_id)

    return app


if __name__ == "__main__":
    app = create_app()
    init_db()
    # app.run(debug=True, host="0.0.0.0")
    logger.setLevel(logging.INFO)
    # serve(app, host="0.0.0.0", port=8080)
    serve(app, host="localhost", port=8080)
