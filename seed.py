"""
Script de inicialización de datos.
Crea los 4 roles del enunciado y 3 tiendas de prueba.
Es idempotente: puedes correrlo varias veces sin duplicar datos.

Uso:  python3 seed.py
"""
from app import create_app
from models import db, Rol, Tienda


ROLES_INICIALES = [
    ('Administrador', 'Acceso total al sistema'),
    ('Gerente',       'Gestiona productos de su tienda'),
    ('Empleado',      'Consulta productos y actualiza stock'),
    ('Auditor',       'Solo lectura, genera reportes'),
]

TIENDAS_INICIALES = [
    ('TechStore Lima Centro', 'Lima',     'Av. Javier Prado 123'),
    ('TechStore Arequipa',    'Arequipa', 'Calle Mercaderes 456'),
    ('TechStore Trujillo',    'Trujillo', 'Av. España 789'),
]


def seed_roles():
    creados = 0
    for nombre, descripcion in ROLES_INICIALES:
        if not Rol.query.filter_by(nombre=nombre).first():
            db.session.add(Rol(nombre=nombre, descripcion=descripcion))
            creados += 1
    return creados


def seed_tiendas():
    creadas = 0
    for nombre, ciudad, direccion in TIENDAS_INICIALES:
        if not Tienda.query.filter_by(nombre=nombre).first():
            db.session.add(Tienda(nombre=nombre, ciudad=ciudad, direccion=direccion))
            creadas += 1
    return creadas


def main():
    app = create_app()
    with app.app_context():
        n_roles = seed_roles()
        n_tiendas = seed_tiendas()
        db.session.commit()
        print(f'✓ Roles creados:   {n_roles} (existentes: {len(ROLES_INICIALES) - n_roles})')
        print(f'✓ Tiendas creadas: {n_tiendas} (existentes: {len(TIENDAS_INICIALES) - n_tiendas})')


if __name__ == '__main__':
    main()