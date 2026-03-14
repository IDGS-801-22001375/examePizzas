from . import clientes
from models import db, Cliente
from flask import render_template, request, redirect, url_for, flash
import forms


@clientes.route("/", methods=['GET'])
def index():
    q = (request.args.get("q") or "").strip()
    query = db.session.query(Cliente)
    if q:
        query = query.filter(Cliente.nombre.like("%" + q + "%"))
    clientes_lista = query.order_by(Cliente.id_cliente.desc()).all()
    return render_template("clientes/index.html", clientes=clientes_lista, q=q)


@clientes.route("/<int:id_cliente>", methods=['GET'])
def detalle(id_cliente):
    cliente = db.session.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
    if not cliente:
        return render_template("404.html"), 404
    return render_template("clientes/detalle.html", cliente=cliente)


@clientes.route("/nuevo", methods=['GET', 'POST'])
def nuevo():
    form = forms.ClienteForm(request.form)
    if request.method == 'POST' and form.validate():
        cliente = Cliente(
            nombre=form.nombre.data.strip(),
            direccion=form.direccion.data.strip(),
            telefono=(form.telefono.data or "").strip() or None,
        )
        db.session.add(cliente)
        db.session.commit()
        flash("Cliente registrado correctamente.", "success")
        return redirect(url_for('clientes.index'))
    return render_template("clientes/form.html", form=form, title="Nuevo cliente")


@clientes.route("/<int:id_cliente>/editar", methods=['GET', 'POST'])
def editar(id_cliente):
    cliente = db.session.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
    if not cliente:
        return render_template("404.html"), 404
    form = forms.ClienteForm(request.form, obj=cliente)
    if request.method == 'POST' and form.validate():
        cliente.nombre = form.nombre.data.strip()
        cliente.direccion = form.direccion.data.strip()
        cliente.telefono = (form.telefono.data or "").strip() or None
        db.session.commit()
        flash("Cliente actualizado.", "success")
        return redirect(url_for('clientes.index'))
    return render_template("clientes/form.html", form=form, title="Editar cliente")


@clientes.route("/<int:id_cliente>/eliminar", methods=['POST'])
def eliminar(id_cliente):
    cliente = db.session.query(Cliente).filter(Cliente.id_cliente == id_cliente).first()
    if not cliente:
        return render_template("404.html"), 404
    db.session.delete(cliente)
    db.session.commit()
    flash("Cliente eliminado.", "success")
    return redirect(url_for('clientes.index'))
