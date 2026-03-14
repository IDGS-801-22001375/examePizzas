from datetime import date, datetime
from decimal import Decimal
from uuid import uuid4

from . import pedidos
from models import db, Cliente, Pedido, DetallePedido
from flask import render_template, request, redirect, url_for, flash, session
from forms import PedidoForm, DetallePedidoForm, TAMANOS_PRECIOS

SESSION_KEY = "pedido_tmp"


def _get_tmp_pedido():
    data = session.get(SESSION_KEY)
    if not isinstance(data, dict):
        data = {"cliente_id": None, "fecha": None, "items": []}
        session[SESSION_KEY] = data
    data.setdefault("items", [])
    return data


def _save_tmp_pedido(data):
    session[SESSION_KEY] = data
    session.modified = True


def _tmp_total(items):
    total = Decimal("0.00")
    for it in items:
        total += Decimal(str(it.get("subtotal", "0")))
    return total


@pedidos.route("/", methods=['GET'])
def index():
    pedidos_lista = db.session.query(Pedido).order_by(Pedido.id_pedido.desc()).limit(50).all()
    return render_template("pedidos/index.html", pedidos=pedidos_lista)


@pedidos.route("/nuevo", methods=['GET', 'POST'])
def nuevo():
    tmp = _get_tmp_pedido()

    form_pedido = PedidoForm(request.form)
    clientes_lista = db.session.query(Cliente).order_by(Cliente.nombre.asc()).all()
    form_pedido.cliente_id.choices = [(c.id_cliente, c.nombre + " (#" + str(c.id_cliente) + ")") for c in clientes_lista]

    form_pizza = DetallePedidoForm(request.form)

    action = request.form.get("action")

    if request.method == "POST":
        if action == "set_cliente" and form_pedido.validate():
            form_pedido.cliente_id.choices = [(c.id_cliente, c.nombre + " (#" + str(c.id_cliente) + ")") for c in clientes_lista]
            tmp["cliente_id"] = form_pedido.cliente_id.data
            tmp["fecha"] = form_pedido.fecha.data.isoformat() if form_pedido.fecha.data else None
            _save_tmp_pedido(tmp)
            flash("Cliente asignado al pedido.", "success")
            return redirect(url_for("pedidos.nuevo"))

        if action == "add_pizza" and form_pizza.validate():
            tamano = form_pizza.tamano.data
            ingrediente = ", ".join(form_pizza.ingrediente.data)
            cantidad = int(form_pizza.cantidad.data)
            precio_unit = TAMANOS_PRECIOS.get(tamano, 0)
            subtotal = Decimal(str(precio_unit)) * cantidad
            subtotal = subtotal.quantize(Decimal("0.01"))

            tmp["items"].append({
                "item_id": uuid4().hex,
                "tamano": tamano,
                "ingredientes": ingrediente,
                "cantidad": cantidad,
                "subtotal": str(subtotal),
            })
            _save_tmp_pedido(tmp)
            flash("Pizza agregada al pedido.", "success")
            return redirect(url_for("pedidos.nuevo"))

        if action == "finalizar":
            if not tmp.get("cliente_id"):
                flash("Primero selecciona un cliente.", "warning")
                return redirect(url_for("pedidos.nuevo"))
            if not tmp["items"]:
                flash("Agrega al menos una pizza al pedido.", "warning")
                return redirect(url_for("pedidos.nuevo"))

            cliente = db.session.query(Cliente).filter(Cliente.id_cliente == int(tmp["cliente_id"])).first()
            if not cliente:
                flash("Cliente no encontrado.", "danger")
                return redirect(url_for("pedidos.nuevo"))

            fecha = None
            if tmp.get("fecha"):
                try:
                    fecha = datetime.fromisoformat(tmp["fecha"])
                except (ValueError, TypeError):
                    fecha = None
            if fecha is None:
                fecha = datetime.now()

            pedido = Pedido(id_cliente=cliente.id_cliente, fecha=fecha, total=Decimal("0.00"))
            db.session.add(pedido)
            db.session.flush()

            total = Decimal("0.00")
            for it in tmp["items"]:
                cantidad = int(it["cantidad"])
                tamano = it.get("tamano", "Chica")
                precio_unit = TAMANOS_PRECIOS.get(tamano, 0)
                subtotal = (Decimal(str(precio_unit)) * cantidad).quantize(Decimal("0.01"))
                total += subtotal
                det = DetallePedido(
                    id_pedido=pedido.id_pedido,
                    tamano=tamano,
                    ingredientes=it.get("ingredientes", ""),
                    cantidad=cantidad,
                    subtotal=subtotal,
                )
                db.session.add(det)

            pedido.total = total.quantize(Decimal("0.01"))
            db.session.commit()

            session.pop(SESSION_KEY, None)
            flash("Pedido registrado correctamente. Total a pagar: $" + str(pedido.total), "success")
            return redirect(url_for("pedidos.detalle", id_pedido=pedido.id_pedido))

    total_tmp = _tmp_total(tmp["items"])
    cliente_actual = None
    if tmp.get("cliente_id"):
        cliente_actual = db.session.query(Cliente).filter(Cliente.id_cliente == tmp["cliente_id"]).first()
    fecha_actual = None
    if tmp.get("fecha"):
        try:
            fecha_actual = date.fromisoformat(tmp["fecha"])
        except (ValueError, TypeError):
            fecha_actual = None

    if tmp.get("cliente_id"):
        form_pedido.cliente_id.data = tmp["cliente_id"]
    if fecha_actual:
        form_pedido.fecha.data = fecha_actual

    return render_template(
        "pedidos/nuevo.html",
        pedido_form=form_pedido,
        pizza_form=form_pizza,
        tmp=tmp,
        cliente_actual=cliente_actual,
        fecha_actual=fecha_actual,
        total_tmp=total_tmp,
    )


@pedidos.route("/tmp/<string:item_id>/quitar", methods=['POST'])
def quitar_item(item_id):
    tmp = _get_tmp_pedido()
    items = [it for it in tmp.get("items", []) if it.get("item_id") != item_id]
    tmp["items"] = items
    _save_tmp_pedido(tmp)
    flash("Pizza quitada del pedido.", "success")
    return redirect(url_for("pedidos.nuevo"))


@pedidos.route("/<int:id_pedido>", methods=['GET'])
def detalle(id_pedido):
    pedido = db.session.query(Pedido).filter(Pedido.id_pedido == id_pedido).first()
    if not pedido:
        return render_template("404.html"), 404
    return render_template("pedidos/detalle.html", pedido=pedido)


@pedidos.route("/<int:id_pedido>/detalle/<int:id_detalle>/quitar", methods=['POST'])
def quitar_detalle(id_pedido, id_detalle):
    detalle = db.session.query(DetallePedido).filter(
        DetallePedido.id_detalle == id_detalle,
        DetallePedido.id_pedido == id_pedido,
    ).first()
    if not detalle:
        flash("Detalle no encontrado.", "danger")
        return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))
    pedido = detalle.pedido
    nuevo_total = (Decimal(str(pedido.total)) - detalle.subtotal).quantize(Decimal("0.01"))
    pedido.total = max(nuevo_total, Decimal("0.00"))
    db.session.delete(detalle)
    db.session.commit()
    flash("Ítem quitado del pedido.", "success")
    return redirect(url_for("pedidos.detalle", id_pedido=id_pedido))
