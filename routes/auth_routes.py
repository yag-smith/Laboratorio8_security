"""
Rutas de autenticación.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from controllers.auth_controller import (
    register_user,
    login_user,
    get_current_user,
    setup_mfa,
    enable_mfa,
    verify_mfa,
    disable_mfa,
)

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


# ---------- REGISTRO Y LOGIN ----------
@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    response, status = register_user(data)
    return jsonify(response), status


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    response, status = login_user(data)
    return jsonify(response), status


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    claims = get_jwt()
    response, status = get_current_user(user_id, claims)
    return jsonify(response), status


# ---------- MFA ----------
@auth_bp.route('/mfa/setup', methods=['POST'])
@jwt_required()
def mfa_setup():
    user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('mfa_pending'):
        return jsonify({'error': 'Token pendiente de validación MFA'}), 403
    response, status = setup_mfa(user_id)
    return jsonify(response), status


@auth_bp.route('/mfa/enable', methods=['POST'])
@jwt_required()
def mfa_enable():
    user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('mfa_pending'):
        return jsonify({'error': 'Token pendiente de validación MFA'}), 403
    data = request.get_json(silent=True) or {}
    response, status = enable_mfa(user_id, data)
    return jsonify(response), status


@auth_bp.route('/mfa/verify', methods=['POST'])
@jwt_required()
def mfa_verify():
    """Recibe token pre-MFA y código, devuelve JWT completo."""
    user_id = get_jwt_identity()
    claims = get_jwt()
    data = request.get_json(silent=True) or {}
    response, status = verify_mfa(user_id, claims, data)
    return jsonify(response), status


@auth_bp.route('/mfa/disable', methods=['POST'])
@jwt_required()
def mfa_disable():
    user_id = get_jwt_identity()
    claims = get_jwt()
    if claims.get('mfa_pending'):
        return jsonify({'error': 'Token pendiente de validación MFA'}), 403
    data = request.get_json(silent=True) or {}
    response, status = disable_mfa(user_id, data)
    return jsonify(response), status