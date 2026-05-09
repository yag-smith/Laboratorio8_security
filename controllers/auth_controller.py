"""
Controlador de autenticación.
Lógica de negocio: registro, login y MFA.
"""
import io
import base64
from datetime import datetime, timedelta

import pyotp
import qrcode
from flask import current_app
from flask_jwt_extended import create_access_token

from models import db, User, Tienda
from utils.validators import validate_email_format, validate_password_strength


# ============================================================
# REGISTRO
# ============================================================
def register_user(data):
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    nombre_completo = (data.get('nombre_completo') or '').strip()
    tienda_id = data.get('tienda_id')

    if not email or not password or not nombre_completo:
        return {
            'error': 'Campos requeridos',
            'detalle': 'email, password y nombre_completo son obligatorios',
        }, 400

    email_ok, email_error = validate_email_format(email)
    if not email_ok:
        return {'error': 'Email inválido', 'detalle': email_error}, 400

    pwd_ok, pwd_errores = validate_password_strength(password)
    if not pwd_ok:
        return {
            'error': 'Contraseña débil',
            'requisitos_no_cumplidos': pwd_errores,
        }, 400

    if User.query.filter_by(email=email).first():
        return {'error': 'Email ya registrado'}, 409

    if tienda_id is not None:
        tienda = db.session.get(Tienda, tienda_id)
        if not tienda:
            return {'error': 'Tienda no encontrada', 'tienda_id': tienda_id}, 400

    nuevo_usuario = User(
        email=email,
        nombre_completo=nombre_completo,
        tienda_id=tienda_id,
    )
    nuevo_usuario.set_password(password)

    try:
        db.session.add(nuevo_usuario)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return {'error': 'Error al crear el usuario', 'detalle': str(e)}, 500

    return {
        'mensaje': 'Usuario registrado exitosamente',
        'usuario': nuevo_usuario.to_dict(),
    }, 201


# ============================================================
# LOGIN
# ============================================================
def login_user(data):
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not email or not password:
        return {
            'error': 'Credenciales requeridas',
            'detalle': 'email y password son obligatorios',
        }, 400

    usuario = User.query.filter_by(email=email).first()
    if not usuario:
        return {'error': 'Credenciales inválidas'}, 401

    if not usuario.activo:
        return {'error': 'Cuenta deshabilitada'}, 403

    if usuario.is_locked():
        segundos = int((usuario.bloqueado_hasta - datetime.utcnow()).total_seconds())
        return {
            'error': 'Cuenta bloqueada por demasiados intentos fallidos',
            'bloqueado_hasta': usuario.bloqueado_hasta.isoformat(),
            'segundos_restantes': segundos,
        }, 423

    if usuario.bloqueado_hasta and usuario.bloqueado_hasta <= datetime.utcnow():
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None

    if not usuario.check_password(password):
        usuario.intentos_fallidos += 1
        max_intentos = current_app.config['MAX_LOGIN_ATTEMPTS']

        if usuario.intentos_fallidos >= max_intentos:
            duracion = current_app.config['LOCK_DURATION_MINUTES']
            usuario.bloqueado_hasta = datetime.utcnow() + timedelta(minutes=duracion)
            db.session.commit()
            return {
                'error': 'Cuenta bloqueada por demasiados intentos fallidos',
                'bloqueado_hasta': usuario.bloqueado_hasta.isoformat(),
                'duracion_minutos': duracion,
            }, 423

        db.session.commit()
        return {
            'error': 'Credenciales inválidas',
            'intentos_restantes': max_intentos - usuario.intentos_fallidos,
        }, 401

    # ✅ Contraseña correcta
    usuario.intentos_fallidos = 0
    usuario.bloqueado_hasta = None

    if usuario.mfa_habilitado and usuario.mfa_secret:
        mfa_token = create_access_token(
            identity=str(usuario.id),
            expires_delta=current_app.config['JWT_PRE_MFA_TOKEN_EXPIRES'],
            additional_claims={'mfa_pending': True},
        )
        db.session.commit()
        return {
            'mensaje': 'Credenciales válidas. Ingresa tu código MFA.',
            'mfa_required': True,
            'mfa_token': mfa_token,
        }, 200

    access_token = create_access_token(
        identity=str(usuario.id),
        additional_claims={
            'email': usuario.email,
            'roles': usuario.get_role_names(),
            'tienda_id': usuario.tienda_id,
        },
    )
    db.session.commit()
    return {
        'mensaje': 'Login exitoso',
        'access_token': access_token,
        'usuario': usuario.to_dict(),
    }, 200


# ============================================================
# USUARIO ACTUAL
# ============================================================
def get_current_user(user_id, claims):
    if claims.get('mfa_pending'):
        return {'error': 'Token pendiente de validación MFA'}, 403

    usuario = db.session.get(User, int(user_id))
    if not usuario:
        return {'error': 'Usuario no encontrado'}, 404

    return usuario.to_dict(), 200


# ============================================================
# MFA - SETUP (genera secret + QR, NO activa aún)
# ============================================================
def setup_mfa(user_id):
    usuario = db.session.get(User, int(user_id))
    if not usuario:
        return {'error': 'Usuario no encontrado'}, 404

    if usuario.mfa_habilitado:
        return {'error': 'MFA ya está habilitado para esta cuenta'}, 400

    # Generar nuevo secret base32 (160 bits de entropía)
    secret = pyotp.random_base32()
    usuario.mfa_secret = secret
    usuario.mfa_intentos = 0
    db.session.commit()

    # URI estándar otpauth:// que reconoce Google Authenticator
    issuer = current_app.config['MFA_ISSUER']
    uri = pyotp.totp.TOTP(secret).provisioning_uri(
        name=usuario.email,
        issuer_name=issuer,
    )

    # Generar QR como PNG en base64
    qr = qrcode.make(uri)
    buf = io.BytesIO()
    qr.save(buf, format='PNG')
    qr_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')

    return {
        'mensaje': 'Escanea el QR con Google Authenticator y confirma con un código',
        'secret': secret,
        'qr_base64': f'data:image/png;base64,{qr_base64}',
        'uri': uri,
        'siguiente_paso': 'POST /api/auth/mfa/enable con {"code":"123456"}',
    }, 200


# ============================================================
# MFA - ENABLE (activa después de validar primer código)
# ============================================================
def enable_mfa(user_id, data):
    usuario = db.session.get(User, int(user_id))
    if not usuario:
        return {'error': 'Usuario no encontrado'}, 404

    if usuario.mfa_habilitado:
        return {'error': 'MFA ya está habilitado'}, 400

    if not usuario.mfa_secret:
        return {'error': 'Debes ejecutar /api/auth/mfa/setup primero'}, 400

    code = (data.get('code') or '').strip()
    if not code:
        return {'error': 'Código MFA requerido'}, 400

    # valid_window=1 acepta el código previo y siguiente (~30s) por desincronización de reloj
    totp = pyotp.TOTP(usuario.mfa_secret)
    if not totp.verify(code, valid_window=1):
        return {'error': 'Código MFA inválido'}, 401

    usuario.mfa_habilitado = True
    usuario.mfa_intentos = 0
    db.session.commit()

    return {
        'mensaje': 'MFA habilitado exitosamente',
        'mfa_habilitado': True,
    }, 200


# ============================================================
# MFA - VERIFY (intercambia token pre-MFA por JWT completo)
# ============================================================
def verify_mfa(user_id, claims, data):
    if not claims.get('mfa_pending'):
        return {
            'error': 'Este endpoint solo acepta tokens pre-MFA del flujo de login'
        }, 400

    usuario = db.session.get(User, int(user_id))
    if not usuario or not usuario.mfa_habilitado or not usuario.mfa_secret:
        return {'error': 'MFA no está configurado para este usuario'}, 400

    code = (data.get('code') or '').strip()
    if not code:
        return {'error': 'Código MFA requerido'}, 400

    max_intentos = current_app.config['MAX_MFA_ATTEMPTS']

    totp = pyotp.TOTP(usuario.mfa_secret)
    if not totp.verify(code, valid_window=1):
        usuario.mfa_intentos += 1

        if usuario.mfa_intentos >= max_intentos:
            duracion = current_app.config['LOCK_DURATION_MINUTES']
            usuario.bloqueado_hasta = datetime.utcnow() + timedelta(minutes=duracion)
            usuario.mfa_intentos = 0
            db.session.commit()
            return {
                'error': 'Demasiados intentos de MFA. Cuenta bloqueada.',
                'bloqueado_hasta': usuario.bloqueado_hasta.isoformat(),
            }, 423

        db.session.commit()
        return {
            'error': 'Código MFA inválido',
            'intentos_restantes': max_intentos - usuario.mfa_intentos,
        }, 401

    # ✅ Código correcto → emitir JWT completo
    usuario.mfa_intentos = 0
    db.session.commit()

    access_token = create_access_token(
        identity=str(usuario.id),
        additional_claims={
            'email': usuario.email,
            'roles': usuario.get_role_names(),
            'tienda_id': usuario.tienda_id,
        },
    )

    return {
        'mensaje': 'MFA verificado. Login completo.',
        'access_token': access_token,
        'usuario': usuario.to_dict(),
    }, 200


# ============================================================
# MFA - DISABLE (requiere password + código actual)
# ============================================================
def disable_mfa(user_id, data):
    usuario = db.session.get(User, int(user_id))
    if not usuario:
        return {'error': 'Usuario no encontrado'}, 404

    if not usuario.mfa_habilitado:
        return {'error': 'MFA no está habilitado'}, 400

    password = data.get('password') or ''
    code = (data.get('code') or '').strip()

    if not password or not code:
        return {
            'error': 'Para desactivar MFA debes confirmar password y código actual',
        }, 400

    if not usuario.check_password(password):
        return {'error': 'Contraseña incorrecta'}, 401

    totp = pyotp.TOTP(usuario.mfa_secret)
    if not totp.verify(code, valid_window=1):
        return {'error': 'Código MFA inválido'}, 401

    usuario.mfa_habilitado = False
    usuario.mfa_secret = None
    usuario.mfa_intentos = 0
    db.session.commit()

    return {
        'mensaje': 'MFA desactivado',
        'mfa_habilitado': False,
    }, 200