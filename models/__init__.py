from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Importar al final para evitar imports circulares
from .tienda import Tienda  # noqa: E402
from .user import User  # noqa: E402
from .role import Rol, UsuarioRol  # noqa: E402
from .producto import Producto  # noqa: E402

__all__ = ['db', 'Tienda', 'User', 'Rol', 'UsuarioRol', 'Producto']