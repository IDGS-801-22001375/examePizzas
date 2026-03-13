from flask import flash, redirect, render_template, request, url_for

from forms import ClienteForm
from models import Cliente, db

from . import bp


@bp.get("/")
def index():
    q = (request.args.get("q") or "").strip()
    query = Cliente.query
    if q:
        query = query.filter(Cliente.nombre.like(f"%{q}%"))
    clientes = query.order_by(Cliente.id_cliente.desc()).all()
    return render_template("clientes/index.html", clientes=clientes, q=q)


@bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    form = ClienteForm()
    if form.validate_on_submit():
        cliente = Cliente(
            nombre=form.nombre.data.strip(),
            direccion=form.direccion.data.strip(),
            telefono=(form.telefono.data or "").strip() or None,
        )
        db.session.add(cliente)
        db.session.commit()
        flash("Cliente registrado correctamente.", "success")
        return redirect(url_for("clientes.index"))
    return render_template("clientes/form.html", form=form, title="Nuevo cliente")


@bp.route("/<int:id_cliente>/editar", methods=["GET", "POST"])
def editar(id_cliente: int):
    cliente = Cliente.query.get_or_404(id_cliente)
    form = ClienteForm(obj=cliente)
    if form.validate_on_submit():
        cliente.nombre = form.nombre.data.strip()
        cliente.direccion = form.direccion.data.strip()
        cliente.telefono = (form.telefono.data or "").strip() or None
        db.session.commit()
        flash("Cliente actualizado.", "success")
        return redirect(url_for("clientes.index"))
    return render_template("clientes/form.html", form=form, title="Editar cliente")


@bp.post("/<int:id_cliente>/eliminar")
def eliminar(id_cliente: int):
    cliente = Cliente.query.get_or_404(id_cliente)
    db.session.delete(cliente)
    db.session.commit()
    flash("Cliente eliminado.", "success")
    return redirect(url_for("clientes.index"))

