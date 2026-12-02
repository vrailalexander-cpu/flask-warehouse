import random

from decimal import Decimal

import click

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    abort,
    Flask
)

from sqlalchemy import select, func, or_

from .extensions import db
from .models import Product


bp = Blueprint("warehouse", __name__)

def generate_product():

    names = [
        "Футболка",
        "Куртка",
        "Джинси",
        "Светр",
        "Сорочка",
        "Штани",
        "Худі",
        "Пальто",
        "Спортивний костюм",
        "Шорти"
    ]

    brands = [
        "Nike",
        "Adidas",
        "Puma",
        "Reebok",
        "Levi's",
        "Zara",
        "H&M",
        "Under Armour"
    ]

    sizes = ["XS", "S", "M", "L", "XL", "XXL"]

    colors = [
        "Чорний",
        "Білий",
        "Синій",
        "Червоний",
        "Зелений",
        "Сірий"
    ]

    return Product(
        name=random.choice(names),
        brand=random.choice(brands),
        size=random.choice(sizes),
        color=random.choice(colors),
        price=Decimal(
            str(random.randint(200, 5000))
        )
    )

@bp.cli.command("seed")
@click.option(
    "--reset",
    is_flag=True,
    help="Видалити старі товари"
)
def seed(reset):

    if reset:
        db.session.execute(
            db.delete(Product)
        )
        db.session.commit()

    existing = db.session.scalar(
        select(func.count()).select_from(Product)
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

    click.echo("Створено 10 товарів!")

@bp.route("/products", methods=["GET"])
def products():

    q = request.args.get("q", "").strip()

    sort_options = {
        "id": Product.id,
        "-id": Product.id.desc(),
        "price": Product.price,
        "-price": Product.price.desc(),
        "name": Product.name,
        "-name": Product.name.desc()
    }

    sort = request.args.get("sort", "id")

    order = sort_options.get(sort, Product.id)

    query = select(Product)

    if q:
        query = query.where(
            Product.name.icontains(q)
        )

    query = query.order_by(order)

    pagination = db.paginate(
        query,
        per_page=20,
        error_out=False
    )

    total = db.session.scalar(
        select(func.count()).select_from(
            query.order_by(None).subquery()
        )
    )

    return render_template(
        "products.html",
        products=pagination.items,
        pagination=pagination,
        total=total,
        q=q,
        sort=sort
    )

@bp.route(
    "/replenish/<int:count>",
    methods=["POST"]
)
def replenish(count):

    if count < 1 or count > 100:

        return (
            "Кількість повинна бути від 1 до 100",
            400
        )

    products = [
        generate_product()
        for _ in range(count)
    ]

    db.session.add_all(products)

    db.session.commit()

    flash(
        f"Додано {count} нових записів",
        "success"
    )

    return redirect(
        url_for("warehouse.products")
    )

@bp.route("/api/products", methods=["GET"])
def api_products():

    products = db.session.scalars(
        select(Product).order_by(Product.id)
    ).all()

    result = []

    for p in products:

        result.append({
            "id": p.id,
            "name": p.name,
            "brand": p.brand,
            "size": p.size,
            "color": p.color,
            "price": str(p.price)
        })

    return jsonify(result)

@bp.route(
    "/api/products/<int:id>",
    methods=["GET"]
)
def api_product_detail(id):

    product = db.session.get(Product, id)

    if product is None:

        return jsonify({
            "error": "Товар не знайдено"
        }), 404

    return jsonify({
        "id": product.id,
        "name": product.name,
        "brand": product.brand,
        "size": product.size,
        "color": product.color,
        "price": str(product.price)
    })