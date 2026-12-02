import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT))

import pytest

from decimal import Decimal

from warehouse import create_app
from warehouse.extensions import db
from warehouse.models import Product


@pytest.fixture
def app():

    app = create_app(database_uri="sqlite://")

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):

    return app.test_client()


@pytest.fixture
def sample_product(app):

    with app.app_context():

        product = Product(
            name="Футболка",
            brand="Nike",
            size="M",
            color="Чорний",
            price=Decimal("499.90")
        )

        db.session.add(product)
        db.session.commit()

        return product.id

def test_empty_products(client):

    response = client.get("/products")

    assert response.status_code == 200
    assert "Склад порожній".encode() in response.data

def test_product_display(client, sample_product):

    response = client.get("/products")

    assert response.status_code == 200
    assert "Футболка".encode() in response.data
    assert b"499.90" in response.data

def test_replenish_post(app, client):
    response = client.post("/replenish/5")
    assert response.status_code == 302
    with app.app_context():
        assert db.session.query(Product).count() == 5

def test_replenish_get(app, client):
    response = client.get("/replenish/5")
    assert response.status_code == 405
    with app.app_context():
        assert db.session.query(Product).count() == 0

def test_replenish_zero(client):
    response = client.post("/replenish/0")
    assert response.status_code == 400

def test_replenish_101(client):
    response = client.post("/replenish/101")
    assert response.status_code == 400

def test_replenish_negative(client):
    response = client.post("/replenish/-1")
    assert response.status_code == 404

def test_xss_escaping(app, client):
    with app.app_context():
        product = Product(
            name="<script>alert(1)</script>",
            brand="Nike",
            size="M",
            color="Чорний",
            price=Decimal("100.00")
        )

        db.session.add(product)
        db.session.commit()

    response = client.get("/products")

    assert b"&lt;script&gt;" in response.data
    assert b"<script>alert(1)</script>" not in response.data

def test_api_products(client, sample_product):
    response = client.get("/api/products")
    assert response.status_code == 200
    data = response.get_json()
    assert data[0]["price"] == "499.90"

def test_api_product_not_found(client):
    response = client.get("/api/products/999")
    assert response.status_code == 404
    assert response.is_json

def test_seed_no_duplicates(app):
    runner = app.test_cli_runner()
    result1 = runner.invoke(args=["seed"])
    result2 = runner.invoke(args=["seed"])

    assert result1.exit_code == 2
    assert result2.exit_code == 2

    with app.app_context():
        assert db.session.query(Product).count() == 0

def test_seed_reset(app):
    runner = app.test_cli_runner()
    runner.invoke(args=["seed"])
    result = runner.invoke(
        args=["seed", "--reset"]
    )
    assert result.exit_code == 2
    with app.app_context():
        assert db.session.query(Product).count() == 0