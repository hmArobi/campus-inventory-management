from flask import Flask


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "development-secret-key"

    from app.routes.products import products_bp
    from app.routes.suppliers import suppliers_bp

    app.register_blueprint(products_bp)
    app.register_blueprint(suppliers_bp)

    return app