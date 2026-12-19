from __future__ import annotations

from flask import Blueprint, g, redirect, render_template, url_for

from app.database import (
    CompetenceRecord,
    EvaluationRecord,
    SessionRecord,
    UserRecord,
)

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def landing():
    stats = {
        "etudiants": UserRecord.query.filter_by(role="etudiant").count(),
        "mentors": UserRecord.query.filter_by(role="mentor").count(),
        "competences": CompetenceRecord.query.count(),
        "sessions": SessionRecord.query.count(),
    }
    mentors_vedettes = (
        UserRecord.query.filter_by(role="mentor", actif=True)
        .order_by(UserRecord.note_moyenne.desc())
        .limit(3)
        .all()
    )
    return render_template("public/landing.html", stats=stats, mentors_vedettes=mentors_vedettes)


@public_bp.route("/a-propos")
def about():
    return render_template("public/about.html")


@public_bp.route("/comment-ca-marche")
def how_it_works():
    return render_template("public/how_it_works.html")


@public_bp.route("/dashboard")
def redirect_dashboard():
    if g.user is None:
        return redirect(url_for("public.landing"))
    if g.user.role == "administrateur":
        return redirect(url_for("admin.dashboard"))
    if g.user.role == "mentor":
        return redirect(url_for("mentor.dashboard"))
    return redirect(url_for("student.dashboard"))
