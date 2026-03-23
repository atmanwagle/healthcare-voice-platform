import os as _os

# The OpenAI Agents SDK tracing module can hang on import when it tries to
# initialize a connection to the tracing ingest endpoint. Disable it unless
# the user explicitly opted in via the environment.
_os.environ.setdefault("OPENAI_AGENTS_DISABLE_TRACING", "1")

# On macOS with framework Python, the default SSL certificates may not be
# installed. Use certifi's bundle as a fallback.
if not _os.environ.get("SSL_CERT_FILE"):
    try:
        import certifi as _certifi
        _os.environ["SSL_CERT_FILE"] = _certifi.where()
    except ImportError:
        pass

__all__ = [
    "settings",
    "errors",
    "agents",
    "tools",
    "cli",
]
