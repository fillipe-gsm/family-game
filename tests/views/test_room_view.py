from family_game.models.group import Group
from family_game.models.question import Question
from family_game.models.room import Room


def _build_question(
    room: Room, title: str, answer: str, hint: str = ""
) -> Question:
    return Question.create(room=room, title=title, answer=answer, hint=hint)


def test_page_has_room_name(tmp_db, tst_app):
    room = Room.create(name="Bathroom")
    response = tst_app.get(f"/room/{room.uuid}")

    assert room.name in response, "page has room name in it"


def test_invalid_room_uuid(tmp_db, tst_app):
    response = tst_app.get("/room/non-existing-room-uuid", status=404)

    assert response.status_code == 404, "no room uuid should mean 404 response"


def test_response_list_existing_groups(tmp_db, tst_app):
    group_red = Group.create(name="Red", color="#ff0000")
    group_blue = Group.create(name="Blue", color="#0000ff")
    group_green = Group.create(name="Green", color="#008000")

    room = Room.create(name="Bathroom")

    response = tst_app.get(f"/room/{room.uuid}")

    for group in (group_red, group_blue, group_green):
        assert group.name in response, "group name should be in response"
        assert group.color in response, "group color should be in response"

        # See url to open a random question for this room for a given group
        new_question_url = tst_app.app.get_url(
            "room_group_next_question", room_uuid=room.uuid, group_id=group.id
        )
        assert new_question_url in response


def test_response_when_no_groups_exist(tmp_db, tst_app):
    room = Room.create(name="Bathroom")

    response = tst_app.get(f"/room/{room.uuid}")

    assert "Nenhum grupo disponível" in response, "no groups exist"


def test_can_send_to_random_question(tmp_db, tst_app):
    """
    When clicking on a group, it should send to a proper new question view.
    """
    room = Room.create(name="Bathroom")

    group_red = Group.create(name="Red", color="#ff0000")
    Group.create(name="Blue", color="#0000ff")
    Group.create(name="Green", color="#008000")

    question = _build_question(
        room=room, title="Question", answer="Answer", hint="Hint"
    )

    url = tst_app.app.get_url("room", room_uuid=room.uuid)
    response = tst_app.get(url)

    group_red_response = response.click(linkid=f"group-link-{group_red.id}")
    assert group_red_response.status_code == 302, (
        "redirect to a random question"
    )
    group_red_response_redirect = group_red_response.follow()

    html_response = group_red_response_redirect.html

    group_container = html_response.find(class_="header__group")
    assert group_red.name in group_container.text, (
        "response opened for the clicked group red"
    )

    question_label = html_response.find(class_="question-title")
    assert question.title in question_label.text, (
        "should load the only existing question for this room"
    )
