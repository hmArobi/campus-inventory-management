from flask import Blueprint, render_template, request, redirect, url_for, flash
import pymysql
from app.db import get_db_connection

products_bp = Blueprint("products", __name__)


@products_bp.route("/products")
def list_products():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM products ORDER BY id DESC")
            products = cursor.fetchall()

        return render_template("products.html", products=products, product=None)

    finally:
        connection.close()


@products_bp.route("/products/add", methods=["POST"])
def add_product():
    name = request.form.get("name", "").strip()
    sku = request.form.get("sku", "").strip()
    category = request.form.get("category", "").strip()
    unit = request.form.get("unit", "pcs").strip()

    try:
        quantity = int(request.form.get("quantity", 0))
        min_stock = int(request.form.get("min_stock", 5))
    except ValueError:
        flash("Quantity and minimum stock must be whole numbers.", "danger")
        return redirect(url_for("products.list_products"))

    if not name or not sku:
        flash("Product name and SKU are required.", "danger")
        return redirect(url_for("products.list_products"))

    if quantity < 0 or min_stock < 0:
        flash("Stock values cannot be negative.", "danger")
        return redirect(url_for("products.list_products"))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO products
                (name, sku, category, quantity, min_stock, unit)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (name, sku, category, quantity, min_stock, unit)
            )

            product_id = cursor.lastrowid

            if quantity > 0:
                cursor.execute(
                    """
                    INSERT INTO stock_transactions
                    (product_id, transaction_type, quantity, note)
                    VALUES (%s, 'IN', %s, %s)
                    """,
                    (product_id, quantity, "Initial stock")
                )

        connection.commit()
        flash("Product added successfully!", "success")

    except pymysql.IntegrityError:
        connection.rollback()
        flash("This SKU already exists. Please use a unique SKU.", "danger")

    finally:
        connection.close()

    return redirect(url_for("products.list_products"))


@products_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM products WHERE id = %s",
                (product_id,)
            )
            product = cursor.fetchone()

            if product is None:
                flash("Product not found.", "danger")
                return redirect(url_for("products.list_products"))

            if request.method == "POST":
                name = request.form.get("name", "").strip()
                sku = request.form.get("sku", "").strip()
                category = request.form.get("category", "").strip()
                unit = request.form.get("unit", "pcs").strip()

                if not name or not sku:
                    flash("Product name and SKU are required.", "danger")
                    return render_template(
                        "products.html",
                        products=[],
                        product=product
                    )

                cursor.execute(
                    """
                    UPDATE products
                    SET name = %s, sku = %s, category = %s, unit = %s,
                        min_stock = %s
                    WHERE id = %s
                    """,
                    (
                        name,
                        sku,
                        category,
                        unit,
                        max(0, int(request.form.get("min_stock", 5))),
                        product_id
                    )
                )

                connection.commit()
                flash("Product updated successfully!", "success")
                return redirect(url_for("products.list_products"))

        return render_template("products.html", products=[], product=product)

    except pymysql.IntegrityError:
        connection.rollback()
        flash("This SKU is already being used by another product.", "danger")
        return redirect(url_for("products.list_products"))

    except ValueError:
        connection.rollback()
        flash("Minimum stock must be a whole number.", "danger")
        return redirect(url_for("products.list_products"))

    finally:
        connection.close()


@products_bp.route("/products/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM products WHERE id = %s",
                (product_id,)
            )

            if cursor.rowcount == 0:
                flash("Product not found.", "danger")
            else:
                connection.commit()
                flash("Product deleted successfully!", "success")

    finally:
        connection.close()

    return redirect(url_for("products.list_products"))
