import click
from flask import Flask

from .config import Config
from .extensions import db, migrate


def create_app(config_class=Config, database_uri=None):

    app = Flask(__name__)

    app.config.from_object(config_class)
    app.config.from_prefixed_env()

    if database_uri is not None:
        app.config["SQLALCHEMY_DATABASE_URI"] = database_uri

    db.init_app(app)
    migrate.init_app(app, db)

    from . import models
    from .models import Product
    from .views import bp, generate_product

    app.register_blueprint(bp)

    app.json.ensure_ascii = False

    @app.cli.command("seed")
    @click.option(
        "--reset",
        is_flag=True,
        help="Видалити старі товари та створити нові"
    )
    def seed(reset):

        if reset:
            db.session.execute(
                db.delete(Product)
            )
            db.session.commit()

            click.echo("Старі товари видалено.")

        existing = db.session.scalar(
            db.select(db.func.count()).select_from(Product)
        )

        if existing > 0:
            click.echo(
                "Склад вже містить товари. "
                "Використайте --reset."
            )
            return

        products = [
            generate_product()
            for _ in range(10)
        ]

        db.session.add_all(products)
        db.session.commit()

        click.echo("Успішно створено 10 товарів!")

    return app
