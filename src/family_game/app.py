from __future__ import annotations

from pathlib import Path
from random import choice
from typing import TYPE_CHECKING
from urllib.parse import urlencode

from bottle import (
    TEMPLATE_PATH,
    Bottle,
    hook,
    redirect,
    request,
    static_file,
    template,
)

from config import settings
from family_game.models.base_model import db
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room

if TYPE_CHECKING:
    from bottle import HTTPError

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

    def render(tpl_name: str, **context):
        """Include required functions in the templating system"""
        # We should be able to call named urls via `url` function
        context["url"] = app.get_url
        return template(tpl_name, **context)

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
    def group_url(group_id: int):
        """Shows current data about group"""
        group: Group = Group.get_by_id_or_404(group_id)

        return render(
            "group.tpl",
            title=group.name,
            group=group,
            group_scores=group.on_going_group_scores(),
            desired_score_per_room=settings.desired_score_per_room,
        )

    @app.route("/room/<room_uuid>", name="room")
    def room_url(room_uuid: str):
        groups = Group.select()
        no_groups = groups.count() == 0

        room = Room.get_by_uuid_or_404(room_uuid)

        return render(
            "room.tpl",
            title=room.name,
            groups=groups,
            no_groups=no_groups,
            room=room,
        )

    @app.get(
        "/room/<room_uuid>/group/<group_id:int>/question/<question_uuid>",
        name="room_group_question",
    )
    def group_room_question(room_uuid: str, group_id: int, question_uuid: str):
        room = Room.get_by_uuid_or_404(room_uuid)
        group = Group.get_by_id_or_404(group_id)
        group_room_score, _ = GroupRoomScore.get_or_create(
            room=room, group=group
        )  # if created, the score comes as zero
        question = Question.get_by_uuid_or_404(question_uuid)

        # In case this is coming from a redirect after a failed attempt
        is_invalid_answer = request.query.get("error", 0) == "1"
        answer_attempt = request.query.get("answer_attempt", "")

        question_group, _ = QuestionGroup.get_or_create(
            question=question, group=group
        )

        # TODO: The hint should appear only after a while in v2
        return render(
            "room_group_question.tpl",
            title=f"Sala: {room.name}",
            room=room,
            group=group,
            group_room_score=group_room_score,
            question=question,
            answered_correctly=question_group.answered_correctly,
            desired_score_per_room=settings.desired_score_per_room,
            is_invalid_answer=is_invalid_answer,
            answer_attempt=answer_attempt,
        )

    @app.post(
        "/room/<room_uuid>/group/<group_id:int>/question/<question_uuid>",
        name="room_group_question_check",
    )
    def group_room_question_check(
        room_uuid: str, group_id: int, question_uuid: str
    ):
        question: Question = Question.get_by_uuid_or_404(question_uuid)
        user_answer = request.forms.answer

        if not _check_answer(question.answer, user_answer):
            # In case of wrong answer, redirect pointing it had an error
            query_params = {"error": 1, "answer_attempt": user_answer}
            encoded_query_params = urlencode(query_params)
            question_url = app.get_url(
                "room_group_question",
                room_uuid=room_uuid,
                group_id=group_id,
                question_uuid=question_uuid,
            )
            redirect(question_url + f"?{encoded_query_params}")

        # Answer is correct, so increase the score and mark the question as
        # answered correctly
        room: Room = Room.get_by_uuid_or_404(room_uuid)
        group: Group = Group.get_by_id_or_404(group_id)

        question_group, _ = QuestionGroup.get_or_create(
            question=question, group=group
        )
        question_group.mark_as_completed()

        group_room_score, _ = GroupRoomScore.get_or_create(
            room=room, group=group
        )
        group_room_score.increase_score()

        query_params = {"error": 0, "answer_attempt": user_answer}
        encoded_query_params = urlencode(query_params)
        question_url = app.get_url(
            "room_group_question",
            room_uuid=room_uuid,
            group_id=group_id,
            question_uuid=question_uuid,
        )
        redirect(question_url + f"?{encoded_query_params}")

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
        room: Room = Room.get_by_uuid_or_404(room_uuid)
        group: Group = Group.get_by_id_or_404(group_id)
        group_room_score, _ = GroupRoomScore.get_or_create(
            room=room, group=group
        )

        # If room has been beaten, just forward to next one
        if group_room_score.room_is_beaten_by_group():
            next_room_url = app.get_url(
                "group_next_room", group_id=group.id, room_uuid=room.uuid
            )
            redirect(next_room_url)

        # In case there are no unanswered questions but the room hasn't been
        # beaten, it means there are not enough questions, so I must raise an
        # exception
        unanswered_questions = Question.unanswered_questions(room, group)
        if unanswered_questions.count() == 0:
            raise ValueError("Unbeated room but no questions left")

        unanswered_question = choice(unanswered_questions)
        question_url = app.get_url(
            "room_group_question",
            room_uuid=room_uuid,
            group_id=group_id,
            question_uuid=unanswered_question.uuid,
        )
        redirect(question_url)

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
        room: Room = Room.get_by_uuid_or_404(room_uuid)
        group: Group = Group.get_by_id_or_404(group_id)

        if group.has_won():
            group_url = app.get_url("group", group_id=group.id)
            redirect(group_url)

        group_room_score, _ = GroupRoomScore.get_or_create(
            room=room, group=group
        )

        # If the current room is still on-going, just redirect to a random
        # question in it
        if not group_room_score.room_is_beaten_by_group():
            next_question_url = app.get_url(
                "room_group_next_question",
                room_uuid=room_uuid,
                group_id=group_id,
            )
            redirect(next_question_url)

        unbeated_rooms = Room.unbeated_rooms_by_group(group)
        if not unbeated_rooms:
            # If there are no unbeated rooms and the group did not win as
            # checked before, this means I have a mismatch in the number of
            # rooms and the desired number of rooms. I'll just raise an error
            # in this case
            raise ValueError("Mismatch in existing and target number of rooms")

        unbeated_room = choice(unbeated_rooms)
        return render(
            "room_is_beaten_by_group.tpl",
            title=f"Sala vencida: {room.name}",
            room=room,
            group=group,
            group_room_score=group_room_score,
            desired_score_per_room=settings.desired_score_per_room,
            next_room=unbeated_room,
        )

    return app


def _check_answer(correct_answer: str, user_answer: str) -> bool:
    """Check if the provided answer is correct or correct enough"""
    handled_user_answer = user_answer.lower().strip()
    return correct_answer.lower() == handled_user_answer


if __name__ == "__main__":
    app = create_app()
    init_db()
    app.run(debug=True)
