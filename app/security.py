from __future__ import annotations

import hmac
import secrets
from functools import wraps

from flask import abort, current_app, flash, g, redirect, request, session, url_for

from app.database import NotificationRecord, UserRecord, db


def generate_csrf_token() -> str:
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(24)
    return session["_csrf_token"]


def validate_csrf() -> None:
    if not current_app.config.get("WTF_CSRF_ENABLED", True):
        return
    token_session = session.get("_csrf_token", "")
    token_form = request.form.get("csrf_token", "") or request.headers.get("X-CSRFToken", "")
    if not token_session or not token_form or not hmac.compare_digest(token_session, token_form):
        abort(403, description="Jeton CSRF invalide ou expiré.")


def load_logged_in_user() -> None:
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
        g.unread_notifications = 0
    else:
        user = db.session.get(UserRecord, user_id)
        if user and user.actif:
            g.user = user
            g.unread_notifications = NotificationRecord.query.filter_by(
                utilisateur_id=user.id, lue=False
            ).count()
        else:
            session.clear()
            g.user = None
            g.unread_notifications = 0


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            return redirect(url_for("auth.login"))
        return view(**kwargs)

    return wrapped_view


def role_required(*roles: str):
    def decorator(view):
        @wraps(view)
        def wrapped_view(**kwargs):
            if g.user is None:
                flash("Veuillez vous connecter pour accéder à cette page.", "warning")
                return redirect(url_for("auth.login"))
            if g.user.role not in roles:
                flash("Accès refusé : vous n'avez pas les permissions requises.", "danger")
                return redirect(url_for("public.redirect_dashboard"))
            return view(**kwargs)

        return wrapped_view

    return decorator
