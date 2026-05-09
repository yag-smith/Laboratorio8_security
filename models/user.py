from datetime import datetime
import bcrypt
from . import db


class User(db.Model):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    nombre_completo = db.Column(db.String(200), nullable=False)
    tienda_id = db.Column(db.Integer, db.ForeignKey('tiendas.id'), nullable=True)

    # MFA
    mfa_habilitado = db.Column(db.Boolean, default=False, nullable=False)
    mfa_secret = db.Column(db.String(255), nullable=True)
    mfa_intentos = db.Column(db.Integer, default=0, nullable=False)

    # Estado / bloqueo
    activo = db.Column(db.Boolean, default=True, nullable=False)
    intentos_fallidos = db.Column(db.Integer, default=0, nullable=False)
    bloqueado_hasta = db.Column(db.DateTime, nullable=True)

    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relaciones
    tienda = db.relationship('Tienda', backref='usuarios', lazy='joined')
    roles_asignados = db.relationship(
        'UsuarioRol',
        foreign_keys='UsuarioRol.usuario_id',
        back_populates='usuario',
        cascade='all, delete-orphan',
        lazy='joined',
    )

    # ---------- Password ----------
    def set_password(self, password: str) -> None:
        """Genera hash bcrypt de la contraseña."""
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, password: str) -> bool:
        """Verifica una contraseña contra el hash almacenado."""
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                self.password_hash.encode('utf-8'),
            )
        except Exception:
            return False

    # ---------- Bloqueo ----------
    def is_locked(self) -> bool:
        if self.bloqueado_hasta and self.bloqueado_hasta > datetime.utcnow():
            return True
        return False

    # ---------- Helpers ----------
    def get_role_names(self):
        return [ur.rol.nombre for ur in self.roles_asignados]

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'email': self.email,
            'nombre_completo': self.nombre_completo,
            'tienda_id': self.tienda_id,
            'tienda': self.tienda.nombre if self.tienda else None,
            'mfa_habilitado': self.mfa_habilitado,
            'roles': self.get_role_names(),
            'activo': self.activo,
        }