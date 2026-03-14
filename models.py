from flask_sqlalchemy import SQLAlchemy
import datetime

db = SQLAlchemy()


class Cliente(db.Model):
    __tablename__ = 'clientes'

    id_cliente = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)
    telefono = db.Column(db.String(20))

    pedidos = db.relationship('Pedido', backref='cliente', lazy='select', cascade='all, delete-orphan')


class Pedido(db.Model):
    __tablename__ = 'pedidos'

    id_pedido = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_cliente = db.Column(db.Integer, db.ForeignKey('clientes.id_cliente', ondelete='RESTRICT'), nullable=False)
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.datetime.now)
    total = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    detalles = db.relationship('DetallePedido', backref='pedido', lazy='select', cascade='all, delete-orphan')


class DetallePedido(db.Model):
    __tablename__ = 'detalle_pedidos'

    id_detalle = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_pedido = db.Column(db.Integer, db.ForeignKey('pedidos.id_pedido', ondelete='RESTRICT'), nullable=False)
    tamano = db.Column(db.String(50), nullable=False)
    ingredientes = db.Column(db.String(200))
    cantidad = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
