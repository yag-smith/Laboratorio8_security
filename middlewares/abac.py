"""
Policy engine para ABAC (Attribute-Based Access Control).
Evalúa atributos del usuario, recurso y acción para decidir
si una operación está permitida.
"""

ACCIONES_VALIDAS = {'leer', 'crear', 'actualizar', 'actualizar_stock', 'eliminar'}


def can_user_perform(usuario, accion, producto=None, payload=None):
    """
    Returns (allowed: bool, reason: str | None)

    Args:
        usuario:  instancia User
        accion:   una de ACCIONES_VALIDAS
        producto: instancia Producto (para acciones sobre recurso existente)
        payload:  dict con datos del request (para 'crear')
    """
    if accion not in ACCIONES_VALIDAS:
        return False, f'Acción "{accion}" no reconocida'

    roles = set(usuario.get_role_names())

    # Administrador: bypass total
    if 'Administrador' in roles:
        return True, None

    # Lectura: cualquier autenticado
    if accion == 'leer':
        return True, None

    # Auditor: solo lectura
    if 'Auditor' in roles:
        return False, 'Auditor solo tiene permisos de lectura'

    # ---- CREAR (Empleado / Gerente) ----
    if accion == 'crear':
        if not payload:
            return False, 'Payload requerido para crear'

        tienda_objetivo = payload.get('tienda_id')
        es_premium = bool(payload.get('es_premium', False))

        if tienda_objetivo != usuario.tienda_id:
            return False, (
                f'Solo puedes crear productos en tu tienda '
                f'(tu tienda_id: {usuario.tienda_id}, intentaste: {tienda_objetivo})'
            )

        # Empleado (sin Gerente): no premium
        if 'Empleado' in roles and 'Gerente' not in roles and es_premium:
            return False, 'Los Empleados no pueden crear productos premium'

        return True, None

    # ---- ACCIONES SOBRE PRODUCTO EXISTENTE ----
    if not producto:
        return False, 'Producto no especificado'

    # Restricción de tienda (Empleado / Gerente)
    if producto.tienda_id != usuario.tienda_id:
        return False, (
            f'El producto pertenece a otra tienda '
            f'(tu tienda_id: {usuario.tienda_id}, producto: {producto.tienda_id})'
        )

    # actualizar / eliminar: no se permite si es premium
    if accion in ('actualizar', 'eliminar') and producto.es_premium:
        return False, 'No se puede modificar/eliminar productos premium'

    # actualizar_stock: permitido aunque sea premium (gestión de inventario)
    return True, None