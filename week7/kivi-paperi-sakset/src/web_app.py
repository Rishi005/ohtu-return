import os
import secrets

from flask import Flask, flash, redirect, render_template, request, session, url_for

from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu
from tuomari import Tuomari


MODE_NAMES = {
    "pvp": "Kaksi pelaajaa",
    "ai": "Tekoäly",
    "improved": "Parannettu tekoäly",
}
MOVE_NAMES = {
    "k": "Kivi",
    "p": "Paperi",
    "s": "Sakset",
}
IMPROVED_AI_MEMORY_SIZE = 10


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config is not None:
        app.config.update(test_config)

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            game=session.get("game"),
            mode_names=MODE_NAMES,
            move_names=MOVE_NAMES,
            wins_to_finish=Tuomari.VOITTOON_TARVITTAVAT_PISTEET,
            win_lead=Tuomari.VOITTOJOHTO,
        )

    @app.post("/start")
    def start_game():
        mode = request.form.get("mode")
        if mode not in MODE_NAMES:
            flash("Valitse pelimuoto.", "error")
            return redirect(url_for("index"))

        session["game"] = {
            "mode": mode,
            "scores": {"first": 0, "second": 0, "ties": 0},
            "ai_turns": 0,
            "history": [],
            "game_over": False,
        }
        return redirect(url_for("index"))

    @app.post("/round")
    def play_round():
        game = session.get("game")
        if not isinstance(game, dict) or game.get("mode") not in MODE_NAMES:
            session.pop("game", None)
            flash("Aloita uusi peli ennen siirtojen tekemistä.", "error")
            return redirect(url_for("index"))

        scores = game["scores"]
        judge = Tuomari()
        judge.ekan_pisteet = scores["first"]
        judge.tokan_pisteet = scores["second"]
        judge.tasapelit = scores["ties"]
        if game.get("game_over") or judge.onko_peli_paattynyt():
            game["game_over"] = True
            session["game"] = game
            flash("Peli on jo päättynyt. Aloita uusi peli.", "error")
            return redirect(url_for("index"))

        first_move = request.form.get("first_move")
        if first_move not in MOVE_NAMES:
            flash("Valitse kelvollinen siirto.", "error")
            return redirect(url_for("index"))

        if game["mode"] == "pvp":
            second_move = request.form.get("second_move")
            if second_move not in MOVE_NAMES:
                flash("Valitse kelvollinen siirto molemmille pelaajille.", "error")
                return redirect(url_for("index"))
        elif game["mode"] == "ai":
            ai = Tekoaly()
            for _ in range(game["ai_turns"]):
                ai.anna_siirto()
            second_move = ai.anna_siirto()
        else:
            ai = TekoalyParannettu(IMPROVED_AI_MEMORY_SIZE)
            for previous_move in game["history"]:
                ai.aseta_siirto(previous_move)
            second_move = ai.anna_siirto()

        judge.kirjaa_siirto(first_move, second_move)

        if judge.tasapelit > scores["ties"]:
            outcome = "Tasapeli!"
        elif judge.ekan_pisteet > scores["first"]:
            outcome = "Sinä voitit!" if game["mode"] != "pvp" else "Pelaaja 1 voitti!"
        else:
            outcome = "Tietokone voitti!" if game["mode"] != "pvp" else "Pelaaja 2 voitti!"

        updated_game = {
            **game,
            "scores": {
                "first": judge.ekan_pisteet,
                "second": judge.tokan_pisteet,
                "ties": judge.tasapelit,
            },
            "last_round": {
                "first_move": MOVE_NAMES[first_move],
                "second_move": MOVE_NAMES[second_move],
                "outcome": outcome,
            },
            "game_over": judge.onko_peli_paattynyt(),
        }

        if game["mode"] == "ai":
            updated_game["ai_turns"] = (game["ai_turns"] + 1) % 3
        elif game["mode"] == "improved":
            ai.aseta_siirto(first_move)
            updated_game["history"] = (game["history"] + [first_move])[
                -IMPROVED_AI_MEMORY_SIZE:
            ]

        session["game"] = updated_game
        return redirect(url_for("index"))

    @app.post("/reset")
    def reset_game():
        session.pop("game", None)
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run()
