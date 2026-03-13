from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import uuid4

from flask import flash, redirect, render_template, request, session, url_for
from sqlalchemy.orm import joinedload

from forms import PedidoForm, PizzaEnPedidoForm
from models import Cliente, DetallePedido, Pedido, Pizza, db

from . import bp


SESSION_KEY = "pedido_tmp"


def _get_tmp_pedido() -> dict:
    data = session.get(SESSION_KEY)
    if not isinstance(data, dict):
        data = {"cliente_id": None, "fecha": None, "items": []}
        session[SESSION_KEY] = data
    data.setdefault("items", [])
    return data


def _save_tmp_pedido(data: dict) -> None:
    session[SESSION_KEY] = data
    session.modified = True


def _tmp_total(items: list[dict]) -> Decimal:
    total = Decimal("0.00")
    for it in items:
        total += Decimal(str(it.get("subtotal", "0")))
    return total


@bp.get("/")
def index():
    pedidos = (
        Pedido.query.options(joinedload(Pedido.cliente))
        .order_by(Pedido.id_pedido.desc())
        .limit(50)
        .all()
    )
    return render_template("pedidos/index.html", pedidos=pedidos)


@bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    tmp = _get_tmp_pedido()

    pedido_form = PedidoForm()
    clientes = Cliente.query.order_by(Cliente.nombre.asc()).all()
    pedido_form.cliente_id.choices = [(c.id_cliente, f"{c.nombre} (#{c.id_cliente})") for c in clientes]

    pizza_form = PizzaEnPedidoForm()
    pizzas = Pizza.query.order_by(Pizza.nombre.asc()).all()
    pizza_form.pizza_id.choices = [(p.id_pizza, f"{p.nombre} - {p.tamano} (${p.precio})") for p in pizzas]

    action = request.form.get("action")  # "set_cliente" | "add_pizza" | "finalizar"

    if request.method == "POST":
        if action == "set_cliente" and pedido_form.validate_on_submit():
            tmp["cliente_id"] = pedido_form.cliente_id.data
            tmp["fecha"] = (pedido_form.fecha.data.isoformat() if pedido_form.fecha.data else None)
            _save_tmp_pedido(tmp)
            flash("Cliente asignado al pedido.", "success")
            return redirect(url_for("pedidos.nuevo"))

        if action == "add_pizza" and pizza_form.validate_on_submit():
            pizza = Pizza.query.get_or_404(pizza_form.pizza_id.data)
            cantidad = int(pizza_form.cantidad.data)
            subtotal = (Decimal(str(pizza.precio)) * Decimal(cantidad)).quantize(Decimal("0.01"))

            tmp["items"].append(
                {
                    "item_id": uuid4().hex,
                    "pizza_id": pizza.id_pizza,
                    "nombre": pizza.nombre,
                    "tamano": pizza_form.tamano.data,
                    "ingredientes": (pizza_form.ingredientes.data or "").strip(),
                    "cantidad": cantidad,
                    "precio": str(pizza.precio),
                    "subtotal": str(subtotal),
                }
            )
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

            cliente = Cliente.query.get_or_404(int(tmp["cliente_id"]))
            fecha = None
            if tmp.get("fecha"):
                try:
                    fecha = datetime.fromisoformat(tmp["fecha"])
                except ValueError:
                    fecha = None
            if fecha is None:
                fecha = datetime.utcnow()

            pedido = Pedido(cliente=cliente, fecha=fecha, total=Decimal("0.00"))
            db.session.add(pedido)
            db.session.flush()  # obtain id_pedido

            total = Decimal("0.00")
            for it in tmp["items"]:
                pizza = Pizza.query.get_or_404(int(it["pizza_id"]))
                cantidad = int(it["cantidad"])
                subtotal = (Decimal(str(pizza.precio)) * Decimal(cantidad)).quantize(Decimal("0.01"))
                total += subtotal
                db.session.add(
                    DetallePedido(
                        pedido=pedido,
                        pizza=pizza,
                        cantidad=cantidad,
                        subtotal=subtotal,
                    )
                )

            pedido.total = total.quantize(Decimal("0.01"))
            db.session.commit()

            session.pop(SESSION_KEY, None)
            flash(f"Pedido registrado correctamente. Total a pagar: ${pedido.total}", "success")
            return redirect(url_for("pedidos.detalle", id_pedido=pedido.id_pedido))

    total_tmp = _tmp_total(tmp["items"])
    cliente_actual = Cliente.query.get(tmp["cliente_id"]) if tmp.get("cliente_id") else None
    fecha_actual = None
    if tmp.get("fecha"):
        try:
            fecha_actual = date.fromisoformat(tmp["fecha"])
        except ValueError:
            fecha_actual = None

    return render_template(
        "pedidos/nuevo.html",
        pedido_form=pedido_form,
        pizza_form=pizza_form,
        tmp=tmp,
        cliente_actual=cliente_actual,
        fecha_actual=fecha_actual,
        total_tmp=total_tmp,
    )


@bp.post("/tmp/<string:item_id>/quitar")
def quitar_item(item_id: str):
    tmp = _get_tmp_pedido()
    items = [it for it in tmp.get("items", []) if it.get("item_id") != item_id]
    tmp["items"] = items
    _save_tmp_pedido(tmp)
    flash("Pizza quitada del pedido.", "success")
    return redirect(url_for("pedidos.nuevo"))


@bp.get("/<int:id_pedido>")
def detalle(id_pedido: int):
    pedido = (
        Pedido.query.options(
            joinedload(Pedido.cliente),
            joinedload(Pedido.detalles).joinedload(DetallePedido.pizza),
        )
        .filter_by(id_pedido=id_pedido)
        .first_or_404()
    )
    return render_template("pedidos/detalle.html", pedido=pedido)

