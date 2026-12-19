import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuration principale de l'application Flask KNOWLINK."""

    SECRET_KEY = os.environ.get("KNOWLINK_SECRET_KEY", "knowlink-dev-secret-key-2026")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "KNOWLINK_DATABASE_URI",
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'knowlink.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = True


class TestConfig(Config):
    """Configuration isolée pour les tests automatisés."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
