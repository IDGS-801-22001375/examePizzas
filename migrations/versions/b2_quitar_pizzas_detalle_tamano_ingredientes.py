"""Quitar tabla pizzas, detalle_pedidos con tamano e ingredientes

Revision ID: b2_quitar_pizzas
Revises: 4443c3f873dd
Create Date: 2026-03-13

"""
from alembic import op
import sqlalchemy as sa


revision = 'b2_quitar_pizzas'
down_revision = '4443c3f873dd'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_table('detalle_pedidos')
    op.drop_table('pizzas')
    op.create_table('detalle_pedidos',
        sa.Column('id_detalle', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('id_pedido', sa.Integer(), nullable=False),
        sa.Column('tamano', sa.String(length=50), nullable=False),
        sa.Column('ingredientes', sa.String(length=200), nullable=True),
        sa.Column('cantidad', sa.Integer(), nullable=False),
        sa.Column('subtotal', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.ForeignKeyConstraint(['id_pedido'], ['pedidos.id_pedido'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id_detalle')
    )


def downgrade():
    op.drop_table('detalle_pedidos')
    op.create_table('pizzas',
        sa.Column('id_pizza', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('nombre', sa.String(length=100), nullable=False),
        sa.Column('tamano', sa.Enum('Chica', 'Mediana', 'Grande', 'Familiar', name='tamano_pizza'), nullable=False),
        sa.Column('precio', sa.Numeric(precision=8, scale=2), nullable=False),
        sa.PrimaryKeyConstraint('id_pizza')
    )
    op.create_table('detalle_pedidos',
        sa.Column('id_detalle', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('id_pedido', sa.Integer(), nullable=False),
        sa.Column('id_pizza', sa.Integer(), nullable=False),
        sa.Column('cantidad', sa.Integer(), nullable=False),
        sa.Column('subtotal', sa.Numeric(precision=10, scale=2), nullable=False),
        sa.ForeignKeyConstraint(['id_pedido'], ['pedidos.id_pedido'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['id_pizza'], ['pizzas.id_pizza'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id_detalle')
    )
