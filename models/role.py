from datetime import datetime
from . import db


class Rol(db.Model):
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(255))
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    asignaciones = db.relationship(
        'UsuarioRol',
        back_populates='rol',
        lazy='select',
    )

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
        }


class UsuarioRol(db.Model):
    __tablename__ = 'usuario_roles'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    rol_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    asignado_por = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True)
    fecha_asignacion = db.Column(db.DateTime, default=datetime.utcnow)

    # Relaciones — ojo con foreign_keys: UsuarioRol tiene 2 FKs hacia 'usuarios'
    usuario = db.relationship(
        'User',
        foreign_keys=[usuario_id],
        back_populates='roles_asignados',
    )
    rol = db.relationship('Rol', back_populates='asignaciones')
    asignador = db.relationship('User', foreign_keys=[asignado_por])