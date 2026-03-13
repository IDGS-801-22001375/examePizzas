from flask import Blueprint

bp = Blueprint("pizzas", __name__, url_prefix="/pizzas")

from . import routes  # noqa: E402,F401

