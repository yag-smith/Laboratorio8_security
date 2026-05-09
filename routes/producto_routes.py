"""
Rutas de productos. RBAC en el decorador, ABAC dentro del controller.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity

from middlewares.rbac import requiere_autenticacion, requiere_rol
from controllers.producto_controller import (
    listar_productos,
    obtener_producto,
    crear_producto,
    actualizar_producto,
    actualizar_stock,
    eliminar_producto,
)
from models import db, User

producto_bp = Blueprint('productos', __name__, url_prefix='/api/productos')


def _usuario_actual():
    return db.session.get(User, int(get_jwt_identity()))


@producto_bp.route('', methods=['GET'])
@requiere_autenticacion
def get_productos():
    response, status = listar_productos(_usuario_actual())
    return jsonify(response), status


@producto_bp.route('/<int:producto_id>', methods=['GET'])
@requiere_autenticacion
def get_producto(producto_id):
    response, status = obtener_producto(producto_id, _usuario_actual())
    return jsonify(response), status


@producto_bp.route('', methods=['POST'])
@requiere_rol('Empleado', 'Gerente', 'Administrador')
def post_producto():
    data = request.get_json(silent=True) or {}
    response, status = crear_producto(data, _usuario_actual())
    return jsonify(response), status


@producto_bp.route('/<int:producto_id>', methods=['PUT'])
@requiere_rol('Gerente', 'Administrador')
def put_producto(producto_id):
    data = request.get_json(silent=True) or {}
    response, status = actualizar_producto(producto_id, data, _usuario_actual())
    return jsonify(response), status


@producto_bp.route('/<int:producto_id>/stock', methods=['PATCH'])
@requiere_rol('Empleado', 'Gerente', 'Administrador')
def patch_stock(producto_id):
    data = request.get_json(silent=True) or {}
    response, status = actualizar_stock(producto_id, data, _usuario_actual())
    return jsonify(response), status


@producto_bp.route('/<int:producto_id>', methods=['DELETE'])
@requiere_rol('Gerente', 'Administrador')
def delete_producto(producto_id):
    response, status = eliminar_producto(producto_id, _usuario_actual())
    return jsonify(response), status