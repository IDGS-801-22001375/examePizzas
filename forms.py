from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import (
    DateField,
    DecimalField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional


TAMANOS_PIZZA = [("Chica", "Chica"), ("Mediana", "Mediana"), ("Grande", "Grande"), ("Familiar", "Familiar")]

DIAS_SEMANA_ES = [
    ("lunes", "Lunes"),
    ("martes", "Martes"),
    ("miercoles", "Miércoles"),
    ("jueves", "Jueves"),
    ("viernes", "Viernes"),
    ("sabado", "Sábado"),
    ("domingo", "Domingo"),
]

MESES_ES = [
    ("enero", "Enero"),
    ("febrero", "Febrero"),
    ("marzo", "Marzo"),
    ("abril", "Abril"),
    ("mayo", "Mayo"),
    ("junio", "Junio"),
    ("julio", "Julio"),
    ("agosto", "Agosto"),
    ("septiembre", "Septiembre"),
    ("octubre", "Octubre"),
    ("noviembre", "Noviembre"),
    ("diciembre", "Diciembre"),
]


class ClienteForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=100)])
    direccion = StringField("Dirección", validators=[DataRequired(), Length(max=200)])
    telefono = StringField("Teléfono", validators=[Optional(), Length(max=20)])
    submit = SubmitField("Guardar")


class PizzaForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=100)])
    tamano = SelectField("Tamaño", choices=TAMANOS_PIZZA, validators=[DataRequired()])
    precio = DecimalField("Precio", places=2, rounding=None, validators=[DataRequired()])
    submit = SubmitField("Guardar")


class PedidoForm(FlaskForm):
    cliente_id = SelectField("Cliente", coerce=int, validators=[DataRequired()])
    fecha = DateField("Fecha", validators=[Optional()])
    submit = SubmitField("Crear pedido")


class PizzaEnPedidoForm(FlaskForm):
    pizza_id = SelectField("Pizza", coerce=int, validators=[DataRequired()])
    tamano = SelectField("Tamaño", choices=TAMANOS_PIZZA, validators=[DataRequired()])
    ingredientes = TextAreaField("Ingredientes", validators=[Optional(), Length(max=500)])
    cantidad = IntegerField("Cantidad", validators=[DataRequired(), NumberRange(min=1, max=99)])
    submit = SubmitField("Agregar")


class ReporteDiaForm(FlaskForm):
    dia = SelectField("Día", choices=DIAS_SEMANA_ES, validators=[DataRequired()])
    submit = SubmitField("Consultar")


class ReporteMesForm(FlaskForm):
    mes = SelectField("Mes", choices=MESES_ES, validators=[DataRequired()])
    submit = SubmitField("Consultar")

