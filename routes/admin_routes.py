"""
Rutas de administración. Todas requieren rol Administrador.
"""
from flask import Blueprint, request, jsonify
from middlewares.rbac import requiere_rol
from controllers.admin_controller import (
    listar_usuarios,
    obtener_usuario,
    listar_roles,
    asignar_rol,
    quitar_rol,
)

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


@admin_bp.route('/usuarios', methods=['GET'])
@requiere_rol('Administrador')
def get_usuarios():
    response, status = listar_usuarios()
    return jsonify(response), status


@admin_bp.route('/usuarios/<int:usuario_id>', methods=['GET'])
@requiere_rol('Administrador')
def get_usuario(usuario_id):
    response, status = obtener_usuario(usuario_id)
    return jsonify(response), status


@admin_bp.route('/roles', methods=['GET'])
@requiere_rol('Administrador')
def get_roles():
    response, status = listar_roles()
    return jsonify(response), status


@admin_bp.route('/usuarios/<int:usuario_id>/roles', methods=['POST'])
@requiere_rol('Administrador')
def post_asignar_rol(usuario_id):
    data = request.get_json(silent=True) or {}
    response, status = asignar_rol(usuario_id, data)
    return jsonify(response), status


@admin_bp.route('/usuarios/<int:usuario_id>/roles/<int:rol_id>', methods=['DELETE'])
@requiere_rol('Administrador')
def delete_quitar_rol(usuario_id, rol_id):
    response, status = quitar_rol(usuario_id, rol_id)
    return jsonify(response), status