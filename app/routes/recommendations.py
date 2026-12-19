from __future__ import annotations

import json

from flask import Blueprint, g, render_template, request

from app.database import CompetenceRecord
from app.security import role_required
from app.services import KnowlinkService

recommendations_bp = Blueprint("recommendations", __name__, url_prefix="/recommandations")


@recommendations_bp.route("/")
@role_required("etudiant")
def index():
    strategie = request.args.get("strategie", "competences")
    if strategie not in ("competences", "reputation"):
        strategie = "competences"

    resultats = KnowlinkService.recommander_mentors(
        g.user.id, strategie=strategie, top_n=8
    )
    competences = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    objectifs = json.loads(g.user.objectifs_json or "[]")
    return render_template(
        "student/recommendations.html",
        strategie=strategie,
        resultats=resultats,
        competences=competences,
        objectifs=objectifs,
    )
