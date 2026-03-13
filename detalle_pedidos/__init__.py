from flask import Blueprint

bp = Blueprint("detalle_pedidos", __name__, url_prefix="/detalle-pedidos")

from . import routes  # noqa: E402,F401

