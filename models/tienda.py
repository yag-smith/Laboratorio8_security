from . import db


class Tienda(db.Model):
    __tablename__ = 'tiendas'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    ciudad = db.Column(db.String(100))
    direccion = db.Column(db.String(255))

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'ciudad': self.ciudad,
            'direccion': self.direccion,
        }