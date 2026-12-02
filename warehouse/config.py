import os


class Config:
    SECRET_KEY = os.getenv(
        "FLASK_SECRET_KEY",
        "development-secret-key"
    )

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "FLASK_SQLALCHEMY_DATABASE_URI",
        "sqlite:///warehouse.db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite://"