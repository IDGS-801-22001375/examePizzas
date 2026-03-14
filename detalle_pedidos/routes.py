from decimal import Decimal

from . import detalle_pedidos
from models import db, Pedido, DetallePedido
from flask import render_template, request, redirect, url_for, flash
from forms import DetallePedidoForm, TAMANOS_PRECIOS


@detalle_pedidos.route("/pedido/<int:id_pedido>", methods=['GET'])
def por_pedido(id_pedido):
    pedido = db.session.query(Pedido).filter(Pedido.id_pedido == id_pedido).first()
    if not pedido:
        return render_template("404.html"), 404
    detalles = db.session.query(DetallePedido).filter(DetallePedido.id_pedido == id_pedido).all()
    total = sum((d.subtotal for d in detalles), Decimal("0.00"))
    return render_template("detalle_pedidos/por_pedido.html", pedido=pedido, detalles=detalles, total=total)


@detalle_pedidos.route("/pedido/<int:id_pedido>/agregar", methods=['GET', 'POST'])
def agregar(id_pedido):
    pedido = db.session.query(Pedido).filter(Pedido.id_pedido == id_pedido).first()
    if not pedido:
        return render_template("404.html"), 404

    form = DetallePedidoForm(request.form)
    if request.method == 'POST' and form.validate():
        tamano = form.tamano.data
        ingrediente = form.ingrediente.data or ""
        cantidad = int(form.cantidad.data)
        precio_unit = TAMANOS_PRECIOS.get(tamano, 0)
        subtotal = (Decimal(str(precio_unit)) * cantidad).quantize(Decimal("0.01"))

        detalle = DetallePedido(
            id_pedido=id_pedido,
            tamano=tamano,
            ingredientes=ingrediente,
            cantidad=cantidad,
            subtotal=subtotal,
        )
        db.session.add(detalle)

        pedido.total = (Decimal(str(pedido.total)) + subtotal).quantize(Decimal("0.01"))
        db.session.commit()

        flash("Pizza agregada al pedido.", "success")
        return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))

    return render_template("detalle_pedidos/agregar.html", form=form, pedido=pedido)
