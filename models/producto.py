"""
Modelo Producto.
Lo creamos ahora para tener una entidad protegida con RBAC en Paso 9
y con ABAC en Fase 3.
"""
from datetime import datetime
from . import db


class Producto(db.Model):
    __tablename__ = 'productos'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.String(500))
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    es_premium = db.Column(db.Boolean, default=False, nullable=False)
    tienda_id = db.Column(db.Integer, db.ForeignKey('tiendas.id'), nullable=False)

    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    tienda = db.relationship('Tienda', backref='productos', lazy='joined')

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'precio': float(self.precio) if self.precio is not None else 0,
            'stock': self.stock,
            'es_premium': self.es_premium,
            'tienda_id': self.tienda_id,
            'tienda': self.tienda.nombre if self.tienda else None,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
        }