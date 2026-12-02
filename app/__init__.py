from flask import Flask


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "development-secret-key"

    from app.routes.products import products_bp
    from app.routes.suppliers import suppliers_bp
    from app.routes.stock import stock_bp
    from app.routes.reports import reports_bp

    app.register_blueprint(products_bp)
    app.register_blueprint(suppliers_bp)
    app.register_blueprint(stock_bp)
    app.register_blueprint(reports_bp)

    return app