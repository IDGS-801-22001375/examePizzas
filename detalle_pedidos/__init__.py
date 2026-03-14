from flask import Blueprint

detalle_pedidos = Blueprint(
    'detalle_pedidos',
    __name__,
    url_prefix='/detalle-pedidos'
)

from . import routes
