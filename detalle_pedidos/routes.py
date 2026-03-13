from decimal import Decimal

from flask import render_template
from sqlalchemy.orm import joinedload

from models import DetallePedido, Pedido, db

from . import bp


@bp.get("/pedido/<int:id_pedido>")
def por_pedido(id_pedido: int):
    pedido = (
        Pedido.query.options(joinedload(Pedido.cliente))
        .filter_by(id_pedido=id_pedido)
        .first_or_404()
    )
    detalles = (
        DetallePedido.query.options(joinedload(DetallePedido.pizza))
        .filter_by(id_pedido=id_pedido)
        .all()
    )
    total = sum((d.subtotal for d in detalles), Decimal("0.00"))
    return render_template("detalle_pedidos/por_pedido.html", pedido=pedido, detalles=detalles, total=total)

