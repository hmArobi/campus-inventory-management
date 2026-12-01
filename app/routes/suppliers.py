
import pymysql
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.db import get_db_connection


suppliers_bp = Blueprint("suppliers", __name__)


# View all suppliers
@suppliers_bp.route("/suppliers")
def list_suppliers():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM suppliers ORDER BY id DESC")
            suppliers = cursor.fetchall()

        return render_template(
            "suppliers.html",
            suppliers=suppliers
        )

    finally:
        connection.close()


# Add a new supplier
@suppliers_bp.route("/suppliers/add", methods=["POST"])
def add_supplier():

    name = request.form.get("name", "").strip()
    contact_person = request.form.get("contact_person", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    address = request.form.get("address", "").strip()

    if not name:
        flash("Supplier name is required.", "error")
        return redirect(url_for("suppliers.list_suppliers"))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO suppliers
                (name, contact_person, phone, email, address)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (name, contact_person, phone, email, address)
            )

        connection.commit()
        flash("Supplier added successfully!", "success")

    except pymysql.MySQLError:
        connection.rollback()
        flash("Could not add supplier. Please try again.", "error")

    finally:
        connection.close()

    return redirect(url_for("suppliers.list_suppliers"))


# Edit an existing supplier
@suppliers_bp.route(
    "/suppliers/<int:supplier_id>/edit",
    methods=["GET", "POST"]
)
def edit_supplier(supplier_id):

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                "SELECT * FROM suppliers WHERE id = %s",
                (supplier_id,)
            )
            supplier = cursor.fetchone()

            if not supplier:
                flash("Supplier not found.", "error")
                return redirect(url_for("suppliers.list_suppliers"))

            if request.method == "POST":

                name = request.form.get("name", "").strip()
                contact_person = request.form.get(
                    "contact_person", ""
                ).strip()
                phone = request.form.get("phone", "").strip()
                email = request.form.get("email", "").strip()
                address = request.form.get("address", "").strip()

                if not name:
                    flash("Supplier name is required.", "error")
                    return redirect(
                        url_for("suppliers.edit_supplier",
                                supplier_id=supplier_id)
                    )

                cursor.execute(
                    """
                    UPDATE suppliers
                    SET name = %s,
                        contact_person = %s,
                        phone = %s,
                        email = %s,
                        address = %s
                    WHERE id = %s
                    """,
                    (
                        name,
                        contact_person,
                        phone,
                        email,
                        address,
                        supplier_id
                    )
                )

                connection.commit()
                flash("Supplier updated successfully!", "success")

                return redirect(url_for("suppliers.list_suppliers"))

            return render_template(
                "edit_supplier.html",
                supplier=supplier
            )

    except pymysql.MySQLError:
        connection.rollback()
        flash("A database error occurred.", "error")
        return redirect(url_for("suppliers.list_suppliers"))

    finally:
        connection.close()


# Delete a supplier
@suppliers_bp.route(
    "/suppliers/<int:supplier_id>/delete",
    methods=["POST"]
)
def delete_supplier(supplier_id):

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            # Check whether products use this supplier
            cursor.execute(
                "SELECT COUNT(*) AS total FROM products WHERE supplier_id = %s",
                (supplier_id,)
            )
            result = cursor.fetchone()

            if result["total"] > 0:
                flash(
                    "Cannot delete this supplier because products "
                    "are associated with them.",
                    "error"
                )
                return redirect(url_for("suppliers.list_suppliers"))

            cursor.execute(
                "DELETE FROM suppliers WHERE id = %s",
                (supplier_id,)
            )

            if cursor.rowcount == 0:
                flash("Supplier not found.", "error")
            else:
                connection.commit()
                flash("Supplier deleted successfully!", "success")

    except pymysql.MySQLError:
        connection.rollback()
        flash("Could not delete supplier.", "error")

    finally:
        connection.close()

    return redirect(url_for("suppliers.list_suppliers"))
