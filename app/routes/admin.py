from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.database import (
    CompetenceMaitriseeRecord,
    CompetenceRecord,
    EvaluationRecord,
    ModerationLogRecord,
    NotificationRecord,
    ParcoursRecord,
    SessionRecord,
    TransmissionRecord,
    UserRecord,
    db,
)
from app.models import Categorie, KnowlinkError
from app.security import role_required
from app.services import KnowlinkService

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@role_required("administrateur")
def dashboard():
    stats = {
        "total_users": UserRecord.query.count(),
        "total_etudiants": UserRecord.query.filter_by(role="etudiant").count(),
        "total_mentors": UserRecord.query.filter_by(role="mentor").count(),
        "total_sessions": SessionRecord.query.count(),
        "sessions_terminees": SessionRecord.query.filter_by(statut="TERMINE").count(),
        "validations_attente": CompetenceMaitriseeRecord.query.filter_by(validee=False).count(),
        "total_parcours": ParcoursRecord.query.count(),
        "total_transmissions": TransmissionRecord.query.count(),
    }
    recent_logs = (
        ModerationLogRecord.query.order_by(ModerationLogRecord.created_at.desc())
        .limit(6)
        .all()
    )
    pending_comps = (
        CompetenceMaitriseeRecord.query.filter_by(validee=False).limit(5).all()
    )
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        recent_logs=recent_logs,
        pending_comps=pending_comps,
    )


@admin_bp.route("/utilisateurs", methods=["GET", "POST"])
@role_required("administrateur")
def users():
    if request.method == "POST":
        user_id = int(request.form.get("user_id", 0))
        target = db.session.get(UserRecord, user_id)
        if target and target.id != g.user.id:
            target.actif = not target.actif
            db.session.commit()
            flash(
                f"Compte de {target.nom} {'activé' if target.actif else 'suspendu'}.",
                "info",
            )
        return redirect(url_for("admin.users"))

    utilisateurs = UserRecord.query.order_by(UserRecord.created_at.desc()).all()
    return render_template("admin/users.html", utilisateurs=utilisateurs)


@admin_bp.route("/validation-competences", methods=["GET", "POST"])
@role_required("administrateur")
def validate_competencies():
    if request.method == "POST":
        action = request.form.get("action", "valider")
        try:
            if action == "valider":
                cm_id = int(request.form.get("cm_id", 0))
                KnowlinkService.valider_competence_admin(g.user.id, cm_id)
                flash("Compétence validée avec succès.", "success")
            elif action == "creer_competence":
                nom = request.form.get("nom", "").strip()
                cat = request.form.get("categorie", "PROGRAMMATION")
                desc = request.form.get("description", "").strip()
                if not nom:
                    raise KnowlinkError("Le nom de la compétence est obligatoire.")
                db.session.add(CompetenceRecord(nom=nom, categorie=cat, description=desc))
                db.session.commit()
                flash(f"Compétence « {nom} » ajoutée au référentiel.", "success")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("admin.validate_competencies"))

    en_attente = CompetenceMaitriseeRecord.query.filter_by(validee=False).all()
    validees = CompetenceMaitriseeRecord.query.filter_by(validee=True).limit(20).all()
    referentiel = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    return render_template(
        "admin/validate_competencies.html",
        en_attente=en_attente,
        validees=validees,
        referentiel=referentiel,
        categories=Categorie,
    )


@admin_bp.route("/moderation", methods=["GET", "POST"])
@role_required("administrateur")
def moderation():
    if request.method == "POST":
        try:
            eval_id = int(request.form.get("evaluation_id", 0))
            motif = request.form.get("motif", "Contenu inapproprié")
            KnowlinkService.moderer_evaluation(g.user.id, eval_id, motif)
            flash("Évaluation modérée et journalisée.", "warning")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("admin.moderation"))

    evaluations = EvaluationRecord.query.order_by(EvaluationRecord.date.desc()).all()
    logs = ModerationLogRecord.query.order_by(ModerationLogRecord.created_at.desc()).all()
    return render_template("admin/moderation.html", evaluations=evaluations, logs=logs)


@admin_bp.route("/monitoring")
@role_required("administrateur")
def monitoring():
    transmissions = TransmissionRecord.query.order_by(
        TransmissionRecord.created_at.desc()
    ).all()
    sessions = SessionRecord.query.order_by(SessionRecord.date_heure.desc()).all()
    notifications = NotificationRecord.query.order_by(
        NotificationRecord.date_creation.desc()
    ).limit(15).all()
    return render_template(
        "admin/monitoring.html",
        transmissions=transmissions,
        sessions=sessions,
        notifications=notifications,
    )
