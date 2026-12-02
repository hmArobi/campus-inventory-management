
from flask import Blueprint, render_template, request, redirect, url_for, flash
import pymysql

from app.db import get_db_connection
from app.patterns.observer import notify_stock_changed


stock_bp = Blueprint("stock", __name__)


# Display the stock-in page
@stock_bp.route("/stock-in")
def stock_in_page():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id, name, sku, quantity FROM products ORDER BY name"
            )
            products = cursor.fetchall()

        return render_template(
            "stock_in.html",
            products=products
        )

    finally:
        connection.close()


# Record incoming stock
@stock_bp.route("/stock-in", methods=["POST"])
def add_stock():

    product_id = request.form.get("product_id", "").strip()
    quantity_input = request.form.get("quantity", "").strip()
    note = request.form.get("note", "").strip()

    try:
        product_id = int(product_id)
        if product_id <= 0:
            raise ValueError
    except ValueError:
        flash("Please select a valid product.", "error")
        return redirect(url_for("stock.stock_in_page"))

    try:
        quantity = int(quantity_input)
        if quantity <= 0:
            raise ValueError
    except ValueError:
        flash("Quantity must be a positive whole number.", "error")
        return redirect(url_for("stock.stock_in_page"))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, quantity, min_stock
                FROM products
                WHERE id = %s
                FOR UPDATE
                """,
                (product_id,)
            )

            product = cursor.fetchone()

            if not product:
                connection.rollback()
                flash("Selected product does not exist.", "error")
                return redirect(url_for("stock.stock_in_page"))

            cursor.execute(
                """
                UPDATE products
                SET quantity = quantity + %s
                WHERE id = %s
                """,
                (quantity, product_id)
            )

            cursor.execute(
                """
                INSERT INTO stock_transactions
                (product_id, transaction_type, quantity, note)
                VALUES (%s, 'IN', %s, %s)
                """,
                (product_id, quantity, note or None)
            )

        connection.commit()

        new_quantity = product["quantity"] + quantity
        product["quantity"] = new_quantity

        # Observer pattern: notify observers after stock changes
        for message in notify_stock_changed(product):
            flash(message, "error")

        flash(
            f"Stock added successfully! New quantity: {new_quantity}",
            "success"
        )

    except pymysql.MySQLError:
        connection.rollback()
        flash("Database error: stock could not be added.", "error")

    finally:
        connection.close()

    return redirect(url_for("stock.stock_in_page"))


# Display the stock-out page
@stock_bp.route("/stock-out")
def stock_out_page():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, sku, quantity
                FROM products
                ORDER BY name
                """
            )

            products = cursor.fetchall()

        return render_template(
            "stock_out.html",
            products=products
        )

    finally:
        connection.close()


# Record outgoing stock
@stock_bp.route("/stock-out", methods=["POST"])
def add_stock_out():

    product_id = request.form.get("product_id", "").strip()
    quantity_input = request.form.get("quantity", "").strip()
    note = request.form.get("note", "").strip()

    try:
        product_id = int(product_id)

        if product_id <= 0:
            raise ValueError

    except ValueError:
        flash("Please select a valid product.", "error")
        return redirect(url_for("stock.stock_out_page"))

    try:
        quantity = int(quantity_input)

        if quantity <= 0:
            raise ValueError

    except ValueError:
        flash("Quantity must be a positive whole number.", "error")
        return redirect(url_for("stock.stock_out_page"))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, quantity, min_stock
                FROM products
                WHERE id = %s
                FOR UPDATE
                """,
                (product_id,)
            )

            product = cursor.fetchone()

            if not product:
                connection.rollback()
                flash("Selected product does not exist.", "error")
                return redirect(url_for("stock.stock_out_page"))

            if quantity > product["quantity"]:
                connection.rollback()

                flash(
                    f"Insufficient stock! Available quantity: {product['quantity']}",
                    "error"
                )

                return redirect(url_for("stock.stock_out_page"))

            cursor.execute(
                """
                UPDATE products
                SET quantity = quantity - %s
                WHERE id = %s
                """,
                (quantity, product_id)
            )

            cursor.execute(
                """
                INSERT INTO stock_transactions
                (product_id, transaction_type, quantity, note)
                VALUES (%s, 'OUT', %s, %s)
                """,
                (product_id, quantity, note or None)
            )

        connection.commit()

        new_quantity = product["quantity"] - quantity
        product["quantity"] = new_quantity

        # Observer pattern: notify observers after stock changes
        for message in notify_stock_changed(product):
            flash(message, "error")

        flash(
            f"Stock issued successfully! Remaining quantity: {new_quantity}",
            "success"
        )

    except pymysql.MySQLError:
        connection.rollback()
        flash("Database error: stock could not be issued.", "error")

    finally:
        connection.close()

    return redirect(url_for("stock.stock_out_page"))


# Display products with low stock
@stock_bp.route("/low-stock")
def low_stock_page():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, sku, quantity, min_stock, unit
                FROM products
                WHERE quantity <= min_stock
                ORDER BY quantity ASC
                """
            )

            products = cursor.fetchall()

        return render_template(
            "low_stock.html",
            products=products
        )

    finally:
        connection.close()
