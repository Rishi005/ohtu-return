import re

import pytest

from web_app import create_app


@pytest.fixture
def app():
    return create_app({"TESTING": True, "SECRET_KEY": "test-secret"})


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.mark.parametrize(
    ("mode", "title"),
    [
        ("pvp", "Kaksi pelaajaa"),
        ("ai", "Tekoäly"),
        ("improved", "Parannettu tekoäly"),
    ],
)
def test_start_game_shows_round_form_for_each_mode(client, mode, title):
    response = client.post("/start", data={"mode": mode}, follow_redirects=True)

    assert title in response.get_data(as_text=True)
    assert "Pelaa kierros" in response.get_data(as_text=True)


def test_player_round_updates_score_and_reports_tie_and_win(client):
    client.post("/start", data={"mode": "pvp"})

    tie_response = client.post(
        "/round",
        data={"first_move": "k", "second_move": "k"},
        follow_redirects=True,
    )
    assert "Tasapeli!" in tie_response.get_data(as_text=True)
    assert "Tasapelit <strong>1</strong>" in tie_response.get_data(as_text=True)

    win_response = client.post(
        "/round",
        data={"first_move": "p", "second_move": "k"},
        follow_redirects=True,
    )
    html = win_response.get_data(as_text=True)
    assert "Pelaaja 1 voitti!" in html
    assert re.search(r"<span>Pelaaja 1</span>\s*<strong>1</strong>", html)
    assert re.search(r"<span>Pelaaja 2</span>\s*<strong>0</strong>", html)


@pytest.mark.parametrize(
    (
        "winning_first_move",
        "winning_second_move",
        "losing_first_move",
        "losing_second_move",
        "winner",
        "expected_scores",
    ),
    [
        ("p", "k", "k", "p", "Pelaaja 1 voitti!", ("3", "1")),
        ("k", "p", "p", "k", "Pelaaja 2 voitti!", ("1", "3")),
    ],
)
def test_player_game_ends_with_three_wins_and_a_two_win_lead(
    client,
    winning_first_move,
    winning_second_move,
    losing_first_move,
    losing_second_move,
    winner,
    expected_scores,
):
    client.post("/start", data={"mode": "pvp"})

    for _ in range(2):
        client.post(
            "/round",
            data={
                "first_move": winning_first_move,
                "second_move": winning_second_move,
            },
        )
    for _ in range(3):
        client.post("/round", data={"first_move": "s", "second_move": "s"})

    assert 'class="move-form"' in client.get("/").get_data(as_text=True)
    client.post(
        "/round",
        data={"first_move": losing_first_move, "second_move": losing_second_move},
    )
    still_active_html = client.get("/").get_data(as_text=True)
    assert 'class="move-form"' in still_active_html
    assert "Peli päättyi!" not in still_active_html

    response = client.post(
        "/round",
        data={
            "first_move": winning_first_move,
            "second_move": winning_second_move,
        },
        follow_redirects=True,
    )
    html = response.get_data(as_text=True)

    assert "Peli päättyi!" in html
    assert (
        f"{winner} Ottelu päättyi, kun voittajalla oli vähintään 3 voittoa "
        "ja 2 voittoa enemmän kuin vastustajalla."
    ) in html
    assert re.search(
        rf"<span>Pelaaja 1</span>\s*<strong>{expected_scores[0]}</strong>", html
    )
    assert re.search(
        rf"<span>Pelaaja 2</span>\s*<strong>{expected_scores[1]}</strong>", html
    )
    assert 'class="move-form"' not in html

    rejected_response = client.post(
        "/round",
        data={
            "first_move": winning_first_move,
            "second_move": winning_second_move,
        },
        follow_redirects=True,
    )
    rejected_html = rejected_response.get_data(as_text=True)
    assert "Peli on jo päättynyt." in rejected_html
    assert (
        f"{winner} Ottelu päättyi, kun voittajalla oli vähintään 3 voittoa "
        "ja 2 voittoa enemmän kuin vastustajalla."
    ) in rejected_html


@pytest.mark.parametrize(
    (
        "winning_first_move",
        "winning_second_move",
        "losing_first_move",
        "losing_second_move",
        "expected_scores_at_three_two",
        "expected_final_scores",
    ),
    [
        ("p", "k", "k", "p", ("3", "2"), ("4", "2")),
        ("k", "p", "p", "k", ("2", "3"), ("2", "4")),
    ],
)
def test_player_game_continues_at_three_two_until_lead_reaches_two(
    client,
    winning_first_move,
    winning_second_move,
    losing_first_move,
    losing_second_move,
    expected_scores_at_three_two,
    expected_final_scores,
):
    client.post("/start", data={"mode": "pvp"})
    for first_move, second_move in [
        (winning_first_move, winning_second_move),
        (losing_first_move, losing_second_move),
        (winning_first_move, winning_second_move),
        (losing_first_move, losing_second_move),
        (winning_first_move, winning_second_move),
    ]:
        client.post(
            "/round",
            data={"first_move": first_move, "second_move": second_move},
        )

    html_at_three_two = client.get("/").get_data(as_text=True)
    assert "Peli päättyi!" not in html_at_three_two
    assert 'class="move-form"' in html_at_three_two
    assert re.search(
        rf"<span>Pelaaja 1</span>\s*<strong>{expected_scores_at_three_two[0]}</strong>",
        html_at_three_two,
    )
    assert re.search(
        rf"<span>Pelaaja 2</span>\s*<strong>{expected_scores_at_three_two[1]}</strong>",
        html_at_three_two,
    )

    response = client.post(
        "/round",
        data={
            "first_move": winning_first_move,
            "second_move": winning_second_move,
        },
        follow_redirects=True,
    )
    html_at_four_two = response.get_data(as_text=True)
    assert "Peli päättyi!" in html_at_four_two
    assert 'class="move-form"' not in html_at_four_two
    assert re.search(
        rf"<span>Pelaaja 1</span>\s*<strong>{expected_final_scores[0]}</strong>",
        html_at_four_two,
    )
    assert re.search(
        rf"<span>Pelaaja 2</span>\s*<strong>{expected_final_scores[1]}</strong>",
        html_at_four_two,
    )


def test_basic_ai_uses_existing_move_cycle_and_scores_round(client):
    client.post("/start", data={"mode": "ai"})

    expected_moves = ["Paperi", "Sakset", "Kivi"]
    responses = [
        client.post(
            "/round",
            data={"first_move": "k"},
            follow_redirects=True,
        )
        for _ in expected_moves
    ]

    for response, move in zip(responses, expected_moves):
        html = response.get_data(as_text=True)
        assert f"Tietokone valitsi: {move}" in html
        assert "Tietokone</span>" in html

    assert "Tietokone voitti!" in responses[0].get_data(as_text=True)
    assert "Tasapeli!" in responses[2].get_data(as_text=True)


def test_improved_ai_memory_survives_between_rounds(client):
    client.post("/start", data={"mode": "improved"})

    for _ in range(2):
        client.post("/round", data={"first_move": "p"})

    response = client.post(
        "/round",
        data={"first_move": "p"},
        follow_redirects=True,
    )

    assert "Tietokone valitsi: Sakset" in response.get_data(as_text=True)


def test_game_state_is_independent_between_browsers(app):
    first_client = app.test_client()
    second_client = app.test_client()
    first_client.post("/start", data={"mode": "pvp"})
    second_client.post("/start", data={"mode": "ai"})

    first_client.post("/round", data={"first_move": "k", "second_move": "s"})
    second_client.post("/round", data={"first_move": "k"})

    first_html = first_client.get("/").get_data(as_text=True)
    second_html = second_client.get("/").get_data(as_text=True)
    assert "Pelaaja 1 voitti!" in first_html
    assert "Tietokone voitti!" in second_html
    assert re.search(r"<span>Pelaaja 1</span>\s*<strong>1</strong>", first_html)
    assert re.search(r"<span>Pelaaja 2</span>\s*<strong>0</strong>", first_html)
    assert re.search(r"<span>Sinä</span>\s*<strong>0</strong>", second_html)
    assert re.search(r"<span>Tietokone</span>\s*<strong>1</strong>", second_html)


def test_invalid_move_does_not_change_scores(client):
    client.post("/start", data={"mode": "pvp"})

    response = client.post(
        "/round",
        data={"first_move": "invalid", "second_move": "k"},
        follow_redirects=True,
    )
    html = response.get_data(as_text=True)

    assert "Valitse kelvollinen siirto." in html
    assert "Pelaaja 1 voitti!" not in html
    assert "Tasapelit <strong>0</strong>" in html


def test_reset_returns_to_mode_selection(client):
    client.post("/start", data={"mode": "ai"})
    client.post("/round", data={"first_move": "k"})

    response = client.post("/reset", follow_redirects=True)
    html = response.get_data(as_text=True)

    assert "Valitse pelimuoto" in html
    assert "Pelitilanne" not in html
