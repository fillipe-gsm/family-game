"""This is a script to create the game for my house so I can test it"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from config import settings
from family_game.app import create_app
from family_game.models.base_model import db
from family_game.models.group import Group
from family_game.models.group_room_score import GroupRoomScore
from family_game.models.question import Question
from family_game.models.question_group import QuestionGroup
from family_game.models.room import Room

if TYPE_CHECKING:
    from bottle import Bottle


# BASE_URL = "https://three-singers-act.loca.lt"
BASE_URL = "https://fillipe-gsm.expos.es"
QRCODES_ROOT = Path.cwd() / "./scripts/room_qrcodes/"


def create_groups() -> None:
    groups = [
        Group(name="Vermelho", color="#f44336"),
        Group(name="Laranja", color="#fba52b"),
        Group(name="Verde", color="#8FCE00"),
    ]
    Group.bulk_create(groups)


def create_rooms() -> None:
    rooms = [
        Room(name="Quarto Tico", hint="Quadro do Kiss"),
        Room(name="Sala de televisão", hint="Roteador de internet"),
        Room(name="Cozinha", hint="Gás"),
    ]
    Room.bulk_create(rooms)


def save_room_qrcodes(web_app: Bottle) -> None:
    for room in Room.select():  # type: Room
        qrcode_img = room.get_absolute_url_qr_code(web_app, base_url=BASE_URL)
        file_name = QRCODES_ROOT / f"room_{room.name}.png"
        if file_name.exists():
            file_name.unlink()
        qrcode_img.save(file_name)


def create_tico_questions() -> None:
    room = Room.get(name="Quarto Tico")

    questions = [
        Question(
            room=room,
            title="Qual instrumento musical está segurado de ponta cabeça",
            answer="baixo",
            hint="Quadro do KISS",
        ),
        Question(
            room=room,
            title="Qual dança está relacionada com o eletromagnetismo?",
            answer="tango",
            hint="Livro preto de 'Eletromagnetismo para engenheiros'",
        ),
        Question(
            room=room,
            title=(
                "Qual a cor da camisa pendurada da Optibus? "
                "(responda no feminino)"
            ),
            answer="branca",
            hint="Lembre-se: a única *pendurada* dentro guarda-roupa",
        ),
    ]
    Question.bulk_create(questions)


def create_tv_room_questions() -> None:
    room = Room.get(name="Sala de televisão")

    questions = [
        Question(
            room=room,
            title=(
                "O farol tem as cores branca e _________."
                " (responda no feminino)"
            ),
            answer="vermelha",
            hint="Retrato",
        ),
        Question(
            room=room,
            title=(
                "Há nove círculos, e quantos quadrados? (responda por extenso)"
            ),
            answer="um",
            hint="Olhe para o teto",
        ),
        Question(
            room=room,
            title=("Happy ______'_ day!"),
            answer="teacher's",
            hint="Onde colocaria o copo",
        ),
    ]
    Question.bulk_create(questions)


def create_kitchen_questions() -> None:
    room = Room.get(name="Cozinha")

    questions = [
        Question(
            room=room,
            title=("O horário 18:10 aponta para qual fruta?"),
            answer="limão",
            hint="Para onde o ponteiro dos minutos aponta?",
        ),
        Question(
            room=room,
            title=("Há duas grandes e quatro pequenas."),
            answer="bocas",
            hint="Fogão",
        ),
        Question(
            room=room,
            title=("O segundo dos L's."),
            answer="laugh",
            hint="Live _____ love",
        ),
    ]
    Question.bulk_create(questions)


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


def main() -> None:
    init_db()
    create_groups()
    create_rooms()
    create_tico_questions()
    create_kitchen_questions()
    create_tv_room_questions()

    web_app = create_app()
    save_room_qrcodes(web_app)


if __name__ == "__main__":
    main()
