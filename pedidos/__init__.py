from flask import Blueprint

bp = Blueprint("pedidos", __name__, url_prefix="/pedidos")

from . import routes  # noqa: E402,F401

