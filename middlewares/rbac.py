"""
Middleware de RBAC (Role-Based Access Control).

Provee dos decoradores:
  - @requiere_autenticacion: solo usuario logueado y MFA verificado
  - @requiere_rol(*roles): además, exige al menos uno de los roles dados
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt, get_jwt_identity

from models import db, User


def _validar_token():
    """
    Verifica que haya JWT válido y que NO sea pre-MFA.
    Devuelve (usuario, error_response, status). Si error_response no es None,
    la ruta debe devolverlo inmediatamente.
    """
    verify_jwt_in_request()
    claims = get_jwt()

    if claims.get('mfa_pending'):
        return None, jsonify({'error': 'Token pendiente de validación MFA'}), 403

    user_id = get_jwt_identity()
    usuario = db.session.get(User, int(user_id))

    if not usuario or not usuario.activo:
        return None, jsonify({'error': 'Usuario no autorizado'}), 401

    return usuario, None, None


def requiere_autenticacion(fn):
    """Solo exige sesión válida (JWT no pre-MFA, usuario activo)."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        usuario, error_resp, status = _validar_token()
        if error_resp:
            return error_resp, status
        return fn(*args, **kwargs)
    return wrapper


def requiere_rol(*roles_permitidos):
    """
    Exige sesión válida Y al menos uno de los roles dados.

    Uso:
        @requiere_rol('Administrador')
        @requiere_rol('Empleado', 'Gerente', 'Administrador')
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            usuario, error_resp, status = _validar_token()
            if error_resp:
                return error_resp, status

            roles_usuario = set(usuario.get_role_names())
            roles_requeridos = set(roles_permitidos)

            # Si no hay intersección, no tiene permisos
            if not roles_usuario.intersection(roles_requeridos):
                return jsonify({
                    'error': 'No tienes los permisos necesarios',
                    'roles_requeridos': sorted(roles_requeridos),
                    'tus_roles': sorted(roles_usuario),
                }), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator