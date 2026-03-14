from decimal import Decimal

from . import reportes
from models import db, Pedido
from flask import render_template, request
from forms import ReporteDiaForm, ReporteMesForm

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


@reportes.route("/por-dia", methods=['GET', 'POST'])
def por_dia():
    form = ReporteDiaForm(request.form)
    pedidos_lista = []
    total = Decimal("0.00")
    dia_es = None

    if request.method == 'POST' and form.validate():
        dia_es = form.dia.data
        dia_en = DAY_ES_TO_EN.get(dia_es)
        from sqlalchemy import func
        pedidos_lista = db.session.query(Pedido).filter(
            func.dayname(Pedido.fecha) == dia_en
        ).order_by(Pedido.fecha.desc()).all()
        total = sum((p.total for p in pedidos_lista), Decimal("0.00"))

    return render_template(
        "reportes/por_dia.html",
        form=form,
        pedidos=pedidos_lista,
        total=total,
        dia_es=dia_es,
    )


@reportes.route("/por-mes", methods=['GET', 'POST'])
def por_mes():
    form = ReporteMesForm(request.form)
    pedidos_lista = []
    total = Decimal("0.00")
    mes_es = None

    if request.method == 'POST' and form.validate():
        mes_es = form.mes.data
        mes_num = MONTH_ES_TO_NUM.get(mes_es)
        from sqlalchemy import extract
        pedidos_lista = db.session.query(Pedido).filter(
            extract("month", Pedido.fecha) == mes_num
        ).order_by(Pedido.fecha.desc()).all()
        total = sum((p.total for p in pedidos_lista), Decimal("0.00"))

    return render_template(
        "reportes/por_mes.html",
        form=form,
        pedidos=pedidos_lista,
        total=total,
        mes_es=mes_es,
    )
