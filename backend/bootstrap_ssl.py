"""
Configura certificados SSL antes de importar Firebase / Google Auth.

Corrige en Windows: SSLCertVerificationError al llamar oauth2.googleapis.com
"""

import os
import ssl

_SSL_LISTO = False
_SSL_METODO = None


def _set_certifi_vars_if_available():
    try:
        import certifi
        ca = certifi.where()
        os.environ.setdefault('SSL_CERT_FILE', ca)
        os.environ.setdefault('REQUESTS_CA_BUNDLE', ca)
        os.environ.setdefault('CURL_CA_BUNDLE', ca)
        os.environ.setdefault('GRPC_DEFAULT_SSL_ROOTS_FILE_PATH', ca)
        return ca
    except ImportError:
        return None


def configurar_certificados_ssl():
    """Debe llamarse al inicio de app.py, antes de firebase_admin."""
    global _SSL_LISTO, _SSL_METODO
    if _SSL_LISTO:
        return _SSL_METODO

    # 1) Windows / red universitaria: certificados del sistema
    try:
        import truststore

        truststore.inject_into_ssl()
        _SSL_METODO = 'truststore'
        _SSL_LISTO = True
        _set_certifi_vars_if_available()
        return _SSL_METODO
    except ImportError:
        pass

    # 2) Usar certificados del sistema vía pip-system-certs
    try:
        import pip_system_certs.wrapt_requests  # noqa: F401

        _SSL_METODO = 'pip-system-certs'
        _SSL_LISTO = True
        _set_certifi_vars_if_available()
        return _SSL_METODO
    except ImportError:
        pass

    # 3) Bundle Mozilla (certifi)
    try:
        import certifi

        ca = certifi.where()
        os.environ['SSL_CERT_FILE'] = ca
        os.environ['REQUESTS_CA_BUNDLE'] = ca
        os.environ['CURL_CA_BUNDLE'] = ca
        os.environ['GRPC_DEFAULT_SSL_ROOTS_FILE_PATH'] = ca

        def _https_context():
            return ssl.create_default_context(cafile=ca)

        ssl._create_default_https_context = _https_context
        _SSL_METODO = 'certifi'
        _SSL_LISTO = True
        return _SSL_METODO
    except ImportError:
        pass

    _SSL_METODO = 'ninguno'
    _SSL_LISTO = True
    return _SSL_METODO
