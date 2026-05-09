"""
Controlador de administración.
Lógica para gestionar usuarios y roles. Todas las operaciones aquí
requieren el rol Administrador (validado en routes/).
"""
from flask_jwt_extended import get_jwt_identity
from models import db, User, Rol, UsuarioRol


def listar_usuarios():
    usuarios = User.query.order_by(User.id).all()
    return {
        'total': len(usuarios),
        'usuarios': [u.to_dict() for u in usuarios],
    }, 200


def obtener_usuario(usuario_id):
    usuario = db.session.get(User, usuario_id)
    if not usuario:
        return {'error': 'Usuario no encontrado'}, 404
    return usuario.to_dict(), 200


def listar_roles():
    roles = Rol.query.order_by(Rol.id).all()
    return {
        'total': len(roles),
        'roles': [r.to_dict() for r in roles],
    }, 200


def asignar_rol(usuario_id, data):
    rol_nombre = (data.get('rol') or '').strip()
    if not rol_nombre:
        return {'error': 'Campo "rol" requerido'}, 400

    usuario = db.session.get(User, usuario_id)
    if not usuario:
        return {'error': 'Usuario no encontrado'}, 404

    rol = Rol.query.filter_by(nombre=rol_nombre).first()
    if not rol:
        return {
            'error': f'Rol "{rol_nombre}" no existe',
            'roles_disponibles': [r.nombre for r in Rol.query.all()],
        }, 404

    existente = UsuarioRol.query.filter_by(
        usuario_id=usuario_id, rol_id=rol.id
    ).first()
    if existente:
        return {'error': f'El usuario ya tiene el rol "{rol_nombre}"'}, 409

    asignacion = UsuarioRol(
        usuario_id=usuario_id,
        rol_id=rol.id,
        asignado_por=int(get_jwt_identity()),
    )
    db.session.add(asignacion)
    db.session.commit()
    db.session.refresh(usuario)  # refrescar para que to_dict() vea el nuevo rol

    return {
        'mensaje': f'Rol "{rol_nombre}" asignado a {usuario.email}',
        'usuario': usuario.to_dict(),
    }, 200


def quitar_rol(usuario_id, rol_id):
    asignacion = UsuarioRol.query.filter_by(
        usuario_id=usuario_id, rol_id=rol_id
    ).first()

    if not asignacion:
        return {'error': 'El usuario no tiene ese rol asignado'}, 404

    rol_nombre = asignacion.rol.nombre
    db.session.delete(asignacion)
    db.session.commit()

    usuario = db.session.get(User, usuario_id)
    return {
        'mensaje': f'Rol "{rol_nombre}" removido de {usuario.email}',
        'usuario': usuario.to_dict() if usuario else None,
    }, 200