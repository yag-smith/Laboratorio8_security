"""
Promueve un usuario existente al rol Administrador.
Se usa para crear el primer admin del sistema.

Uso:
    python3 bootstrap_admin.py juan@test.com
"""
import sys
from app import create_app
from models import db, User, Rol, UsuarioRol


def bootstrap(email: str) -> bool:
    app = create_app()
    with app.app_context():
        usuario = User.query.filter_by(email=email).first()
        if not usuario:
            print(f'❌ Usuario "{email}" no encontrado.')
            print('   Regístralo primero con POST /api/auth/register.')
            return False

        rol_admin = Rol.query.filter_by(nombre='Administrador').first()
        if not rol_admin:
            print('❌ Rol "Administrador" no existe. Corre: python3 seed.py')
            return False

        existente = UsuarioRol.query.filter_by(
            usuario_id=usuario.id, rol_id=rol_admin.id
        ).first()
        if existente:
            print(f'ℹ️  "{email}" ya es Administrador. Roles: {usuario.get_role_names()}')
            return True

        asignacion = UsuarioRol(
            usuario_id=usuario.id,
            rol_id=rol_admin.id,
            asignado_por=None,  # primer admin, no hay otro que lo haya nombrado
        )
        db.session.add(asignacion)
        db.session.commit()

        print(f'✓ "{email}" ahora es Administrador.')
        print(f'  Roles actuales: {usuario.get_role_names()}')
        return True


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('Uso: python3 bootstrap_admin.py <email>')
        sys.exit(1)
    sys.exit(0 if bootstrap(sys.argv[1]) else 1)