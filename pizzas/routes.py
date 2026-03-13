from decimal import Decimal

from flask import flash, redirect, render_template, request, url_for

from forms import PizzaForm
from models import Pizza, db

from . import bp


@bp.get("/")
def index():
    q = (request.args.get("q") or "").strip()
    query = Pizza.query
    if q:
        query = query.filter(Pizza.nombre.like(f"%{q}%"))
    pizzas = query.order_by(Pizza.id_pizza.desc()).all()
    return render_template("pizzas/index.html", pizzas=pizzas, q=q)


@bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    form = PizzaForm()
    if form.validate_on_submit():
        pizza = Pizza(
            nombre=form.nombre.data.strip(),
            tamano=form.tamano.data,
            precio=Decimal(str(form.precio.data)),
        )
        db.session.add(pizza)
        db.session.commit()
        flash("Pizza registrada correctamente.", "success")
        return redirect(url_for("pizzas.index"))
    return render_template("pizzas/form.html", form=form, title="Nueva pizza")


@bp.route("/<int:id_pizza>/editar", methods=["GET", "POST"])
def editar(id_pizza: int):
    pizza = Pizza.query.get_or_404(id_pizza)
    form = PizzaForm(obj=pizza)
    if form.validate_on_submit():
        pizza.nombre = form.nombre.data.strip()
        pizza.tamano = form.tamano.data
        pizza.precio = Decimal(str(form.precio.data))
        db.session.commit()
        flash("Pizza actualizada.", "success")
        return redirect(url_for("pizzas.index"))
    return render_template("pizzas/form.html", form=form, title="Editar pizza")


@bp.post("/<int:id_pizza>/eliminar")
def eliminar(id_pizza: int):
    pizza = Pizza.query.get_or_404(id_pizza)
    db.session.delete(pizza)
    db.session.commit()
    flash("Pizza eliminada.", "success")
    return redirect(url_for("pizzas.index"))

