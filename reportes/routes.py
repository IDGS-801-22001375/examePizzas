from __future__ import annotations

from decimal import Decimal

from flask import render_template
from sqlalchemy import extract, func
from sqlalchemy.orm import joinedload

from forms import ReporteDiaForm, ReporteMesForm
from models import Pedido, db

from . import bp


DAY_ES_TO_EN = {
    "lunes": "Monday",
    "martes": "Tuesday",
    "miercoles": "Wednesday",
    "jueves": "Thursday",
    "viernes": "Friday",
    "sabado": "Saturday",
    "domingo": "Sunday",
}

MONTH_ES_TO_NUM = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}


@bp.route("/por-dia", methods=["GET", "POST"])
def por_dia():
    form = ReporteDiaForm()
    pedidos = []
    total = Decimal("0.00")
    dia_es = None

    if form.validate_on_submit():
        dia_es = form.dia.data
        dia_en = DAY_ES_TO_EN.get(dia_es)
        pedidos = (
            Pedido.query.options(joinedload(Pedido.cliente))
            .filter(func.dayname(Pedido.fecha) == dia_en)
            .order_by(Pedido.fecha.desc())
            .all()
        )
        total = sum((p.total for p in pedidos), Decimal("0.00"))

    return render_template("reportes/por_dia.html", form=form, pedidos=pedidos, total=total, dia_es=dia_es)


@bp.route("/por-mes", methods=["GET", "POST"])
def por_mes():
    form = ReporteMesForm()
    pedidos = []
    total = Decimal("0.00")
    mes_es = None

    if form.validate_on_submit():
        mes_es = form.mes.data
        mes_num = MONTH_ES_TO_NUM.get(mes_es)
        pedidos = (
            Pedido.query.options(joinedload(Pedido.cliente))
            .filter(extract("month", Pedido.fecha) == mes_num)
            .order_by(Pedido.fecha.desc())
            .all()
        )
        total = sum((p.total for p in pedidos), Decimal("0.00"))

    return render_template("reportes/por_mes.html", form=form, pedidos=pedidos, total=total, mes_es=mes_es)

