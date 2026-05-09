"""
Validadores para registro y autenticación.
"""
import re
from email_validator import validate_email, EmailNotValidError


def validate_email_format(email):
    """
    Valida que el email tenga formato correcto.
    Devuelve (True, None) si es válido, (False, mensaje) si no.
    """
    if not email or not isinstance(email, str):
        return False, 'El email es requerido'

    try:
        # check_deliverability=False: no consultar DNS (más rápido en desarrollo)
        validate_email(email, check_deliverability=False)
        return True, None
    except EmailNotValidError as e:
        return False, str(e)


def validate_password_strength(password):
    """
    Valida que la contraseña cumpla los requisitos del enunciado:
      - Mínimo 8 caracteres
      - Al menos una mayúscula
      - Al menos una minúscula
      - Al menos un número
      - Al menos un carácter especial

    Devuelve (True, []) si es válida, (False, [errores]) si no.
    """
    errores = []

    if not password or not isinstance(password, str):
        return False, ['La contraseña es requerida']

    if len(password) < 8:
        errores.append('Debe tener al menos 8 caracteres')

    if len(password) > 72:
        # Límite técnico de bcrypt
        errores.append('No puede exceder 72 caracteres')

    if not re.search(r'[A-Z]', password):
        errores.append('Debe contener al menos una mayúscula')

    if not re.search(r'[a-z]', password):
        errores.append('Debe contener al menos una minúscula')

    if not re.search(r'[0-9]', password):
        errores.append('Debe contener al menos un número')

    if not re.search(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]', password):
        errores.append('Debe contener al menos un carácter especial (!@#$%^&* etc.)')

    return len(errores) == 0, errores