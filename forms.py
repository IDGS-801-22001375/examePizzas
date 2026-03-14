from wtforms import Form, StringField, SelectField 
from wtforms import IntegerField, DateField, SubmitField, validators, SelectMultipleField
# Constantes para pizzas fijas (sin tabla pizzas)
TAMANOS_PRECIOS = {
    'Chica': 100.00,
    'Mediana': 150.00,
    'Grande': 200.00,
}

TAMANOS_CHOICES = [
    ('Chica', 'Chica ($100.00)'),
    ('Mediana', 'Mediana ($150.00)'),
    ('Grande', 'Grande ($200.00)'),
]

INGREDIENTES_CHOICES = [
    ('Pepperoni', 'Pepperoni'),
    ('Champiñones', 'Champiñones'),
    ('Jalapeños', 'Jalapeños'),
    ('Cebolla', 'Cebolla'),
    ('Pimiento', 'Pimiento'),
    ('Aceituna', 'Aceituna'),
    ('Tocino', 'Tocino'),
    ('Piña', 'Piña'),
    ('Extra queso', 'Extra queso'),
]

DIAS_SEMANA_ES = [
    ('lunes', 'Lunes'),
    ('martes', 'Martes'),
    ('miercoles', 'Miércoles'),
    ('jueves', 'Jueves'),
    ('viernes', 'Viernes'),
    ('sabado', 'Sábado'),
    ('domingo', 'Domingo'),
]

MESES_ES = [
    ('enero', 'Enero'),
    ('febrero', 'Febrero'),
    ('marzo', 'Marzo'),
    ('abril', 'Abril'),
    ('mayo', 'Mayo'),
    ('junio', 'Junio'),
    ('julio', 'Julio'),
    ('agosto', 'Agosto'),
    ('septiembre', 'Septiembre'),
    ('octubre', 'Octubre'),
    ('noviembre', 'Noviembre'),
    ('diciembre', 'Diciembre'),
]


class ClienteForm(Form):
    nombre = StringField('Nombre', [validators.DataRequired(message='Requerido'), validators.Length(max=100)])
    direccion = StringField('Dirección', [validators.DataRequired(message='Requerido'), validators.Length(max=200)])
    telefono = StringField('Teléfono', [validators.Length(max=20)])
    submit = SubmitField('Guardar')


class PedidoForm(Form):
    cliente_id = SelectField('Cliente', [validators.DataRequired(message='Requerido')], coerce=int)
    fecha = DateField('Fecha', [validators.Optional()])
    submit = SubmitField('Crear pedido')


class DetallePedidoForm(Form):
    tamano = SelectField('Tamaño', [validators.DataRequired(message='Requerido')], choices=TAMANOS_CHOICES)
    ingrediente = SelectMultipleField('Ingrediente', [validators.DataRequired(message='Selecciona al menos uno')], choices=INGREDIENTES_CHOICES)
    cantidad = IntegerField('Cantidad', [validators.DataRequired(message='Requerido'), validators.NumberRange(min=1, message='Mínimo 1')])
    submit = SubmitField('Agregar')


class ReporteDiaForm(Form):
    dia = SelectField('Día', [validators.DataRequired(message='Requerido')], choices=DIAS_SEMANA_ES)
    submit = SubmitField('Consultar')


class ReporteMesForm(Form):
    mes = SelectField('Mes', [validators.DataRequired(message='Requerido')], choices=MESES_ES)
    submit = SubmitField('Consultar')
