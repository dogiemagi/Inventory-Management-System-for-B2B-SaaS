from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from config import Config
from models import db

# Blueprints
from api.alerts import alerts_bp
from api.products import products_bp  # if implemented

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database
    db.init_app(app)

    # Register blueprints
    app.register_blueprint(alerts_bp)
    app.register_blueprint(products_bp)  # optional, safe if exists

    # Health check
    @app.route('/health')
    def health_check():
        return jsonify({"status": "ok"}), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
