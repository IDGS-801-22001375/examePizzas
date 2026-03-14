from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from flask_migrate import Migrate

from config import DevelopmentConfig
from models import db

from clientes import clientes
from pedidos import pedidos
from detalle_pedidos import detalle_pedidos
from reportes import reportes

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)
csrf = CSRFProtect(app)
db.init_app(app)
migrate = Migrate(app, db)

app.register_blueprint(clientes)
app.register_blueprint(pedidos)
app.register_blueprint(detalle_pedidos)
app.register_blueprint(reportes)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.route("/")
@app.route("/index")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    csrf.init_app(app)
    app.run(port=5002, debug=True)
