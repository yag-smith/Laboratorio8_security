"""
Controlador de productos.
Las validaciones de DATOS están aquí, las de PERMISOS las hace can_user_perform.
"""
from models import db, Producto, Tienda
from middlewares.abac import can_user_perform


def listar_productos(usuario):
    productos = Producto.query.order_by(Producto.id).all()
    return {
        'total': len(productos),
        'productos': [p.to_dict() for p in productos],
    }, 200


def obtener_producto(producto_id, usuario):
    producto = db.session.get(Producto, producto_id)
    if not producto:
        return {'error': 'Producto no encontrado'}, 404
    return producto.to_dict(), 200


def crear_producto(data, usuario):
    nombre = (data.get('nombre') or '').strip()
    descripcion = (data.get('descripcion') or '').strip()
    precio = data.get('precio')
    stock = data.get('stock', 0)
    tienda_id = data.get('tienda_id')

    if not nombre:
        return {'error': 'Nombre es requerido'}, 400
    if precio is None:
        return {'error': 'Precio es requerido'}, 400
    if tienda_id is None:
        return {'error': 'tienda_id es requerido'}, 400

    try:
        precio = float(precio)
    except (TypeError, ValueError):
        return {'error': 'Precio debe ser numérico'}, 400
    if precio < 0:
        return {'error': 'Precio no puede ser negativo'}, 400

    if not isinstance(stock, int) or stock < 0:
        return {'error': 'Stock debe ser entero >= 0'}, 400

    if not db.session.get(Tienda, tienda_id):
        return {'error': 'Tienda no encontrada'}, 400

    # ABAC check
    allowed, reason = can_user_perform(usuario, 'crear', payload=data)
    if not allowed:
        return {'error': 'Acceso denegado por política', 'detalle': reason}, 403

    producto = Producto(
        nombre=nombre,
        descripcion=descripcion or None,
        precio=precio,
        stock=stock,
        es_premium=bool(data.get('es_premium', False)),
        tienda_id=tienda_id,
    )
    db.session.add(producto)
    db.session.commit()
    return {'mensaje': 'Producto creado', 'producto': producto.to_dict()}, 201


def actualizar_producto(producto_id, data, usuario):
    producto = db.session.get(Producto, producto_id)
    if not producto:
        return {'error': 'Producto no encontrado'}, 404

    allowed, reason = can_user_perform(usuario, 'actualizar', producto=producto)
    if not allowed:
        return {'error': 'Acceso denegado por política', 'detalle': reason}, 403

    if 'nombre' in data:
        nombre = (data['nombre'] or '').strip()
        if not nombre:
            return {'error': 'Nombre no puede estar vacío'}, 400
        producto.nombre = nombre
    if 'descripcion' in data:
        producto.descripcion = (data['descripcion'] or '').strip() or None
    if 'precio' in data:
        try:
            precio = float(data['precio'])
        except (TypeError, ValueError):
            return {'error': 'Precio debe ser numérico'}, 400
        if precio < 0:
            return {'error': 'Precio no puede ser negativo'}, 400
        producto.precio = precio
    if 'es_premium' in data:
        producto.es_premium = bool(data['es_premium'])
    if 'tienda_id' in data:
        if not db.session.get(Tienda, data['tienda_id']):
            return {'error': 'Tienda no encontrada'}, 400
        producto.tienda_id = data['tienda_id']

    db.session.commit()
    return {'mensaje': 'Producto actualizado', 'producto': producto.to_dict()}, 200


def actualizar_stock(producto_id, data, usuario):
    producto = db.session.get(Producto, producto_id)
    if not producto:
        return {'error': 'Producto no encontrado'}, 404

    allowed, reason = can_user_perform(usuario, 'actualizar_stock', producto=producto)
    if not allowed:
        return {'error': 'Acceso denegado por política', 'detalle': reason}, 403

    if 'stock' not in data:
        return {'error': 'Campo "stock" requerido'}, 400
    stock = data['stock']
    if not isinstance(stock, int) or stock < 0:
        return {'error': 'Stock debe ser entero >= 0'}, 400

    producto.stock = stock
    db.session.commit()
    return {'mensaje': 'Stock actualizado', 'producto': producto.to_dict()}, 200


def eliminar_producto(producto_id, usuario):
    producto = db.session.get(Producto, producto_id)
    if not producto:
        return {'error': 'Producto no encontrado'}, 404

    allowed, reason = can_user_perform(usuario, 'eliminar', producto=producto)
    if not allowed:
        return {'error': 'Acceso denegado por política', 'detalle': reason}, 403

    db.session.delete(producto)
    db.session.commit()
    return {'mensaje': 'Producto eliminado', 'id': producto_id}, 200