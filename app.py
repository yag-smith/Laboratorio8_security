from flask import Flask, jsonify, send_from_directory
from flask_jwt_extended import JWTManager

from config import Config
from models import db

jwt = JWTManager()


def create_app():
    app = Flask(__name__, static_folder='static')
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)

    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.producto_routes import producto_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(producto_bp)

    with app.app_context():
        db.create_all()

    # Sirve el frontend en /
    @app.route('/')
    def index():
        return send_from_directory(app.static_folder, 'index.html')

    @app.route('/api/status')
    def status():
        return jsonify({'app': 'TechStore Security', 'status': 'ok', 'version': '0.4.0'})

    @jwt.unauthorized_loader
    def missing_token(reason):
        return jsonify({'error': 'Token no proporcionado', 'detalle': reason}), 401

    @jwt.invalid_token_loader
    def invalid_token(reason):
        return jsonify({'error': 'Token inválido', 'detalle': reason}), 401

    @jwt.expired_token_loader
    def expired_token(jwt_header, jwt_payload):
        return jsonify({'error': 'Token expirado'}), 401

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)