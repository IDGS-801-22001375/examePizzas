from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()


class Cliente(db.Model):
    __tablename__ = "clientes"

    id_cliente: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    direccion: Mapped[str] = mapped_column(String(200), nullable=False)
    telefono: Mapped[str | None] = mapped_column(String(20))

    pedidos: Mapped[list[Pedido]] = relationship(
        "Pedido",
        back_populates="cliente",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Cliente {self.id_cliente} {self.nombre!r}>"


class Pizza(db.Model):
    __tablename__ = "pizzas"

    id_pizza: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    tamano: Mapped[str] = mapped_column(
        Enum("Chica", "Mediana", "Grande", "Familiar", name="tamano_pizza"),
        nullable=False,
    )
    precio: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)

    detalles: Mapped[list[DetallePedido]] = relationship(
        "DetallePedido",
        back_populates="pizza",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Pizza {self.id_pizza} {self.nombre!r} {self.tamano}>"


class Pedido(db.Model):
    __tablename__ = "pedidos"

    id_pedido: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id_cliente: Mapped[int] = mapped_column(
        ForeignKey("clientes.id_cliente", ondelete="RESTRICT"),
        nullable=False,
    )
    fecha: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, default=0)

    cliente: Mapped[Cliente] = relationship("Cliente", back_populates="pedidos")
    detalles: Mapped[list[DetallePedido]] = relationship(
        "DetallePedido",
        back_populates="pedido",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Pedido {self.id_pedido} cliente={self.id_cliente} total={self.total}>"


class DetallePedido(db.Model):
    __tablename__ = "detalle_pedidos"

    id_detalle: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    id_pedido: Mapped[int] = mapped_column(
        ForeignKey("pedidos.id_pedido", ondelete="RESTRICT"),
        nullable=False,
    )
    id_pizza: Mapped[int] = mapped_column(
        ForeignKey("pizzas.id_pizza", ondelete="RESTRICT"),
        nullable=False,
    )
    cantidad: Mapped[int] = mapped_column(nullable=False)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    pedido: Mapped[Pedido] = relationship("Pedido", back_populates="detalles")
    pizza: Mapped[Pizza] = relationship("Pizza", back_populates="detalles")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<DetallePedido {self.id_detalle} pedido={self.id_pedido} pizza={self.id_pizza}>"

