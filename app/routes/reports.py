from flask import Blueprint, Response, abort
from app.db import get_db_connection
from app.patterns.exporter import ExporterFactory

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/reports/export/<file_type>")
def export_inventory(file_type):
    try:
        exporter = ExporterFactory.create_exporter(file_type)
    except ValueError:
        abort(400, description="Use csv or json format.")

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, name, sku, quantity, min_stock
                FROM products
                ORDER BY name
            """)
            products = cursor.fetchall()
    finally:
        connection.close()

    content = exporter.export(products)

    if file_type.lower() == "csv":
        mimetype = "text/csv"
    else:
        mimetype = "application/json"

    return Response(
        content,
        mimetype=mimetype,
        headers={
            "Content-Disposition":
                f"attachment; filename=inventory.{file_type.lower()}"
        }
    )