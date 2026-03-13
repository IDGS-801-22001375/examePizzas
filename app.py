from flask import Flask, render_template
from flask_migrate import Migrate

from config import Config
from models import db

from clientes import bp as clientes_bp
from pizzas import bp as pizzas_bp
from pedidos import bp as pedidos_bp
from detalle_pedidos import bp as detalle_pedidos_bp
from reportes import bp as reportes_bp

def create_app() -> Flask:
	app = Flask(__name__)
	app.config.from_object(Config)

	db.init_app(app)
	Migrate(app, db)

	app.register_blueprint(clientes_bp)
	app.register_blueprint(pizzas_bp)
	app.register_blueprint(pedidos_bp)
	app.register_blueprint(detalle_pedidos_bp)
	app.register_blueprint(reportes_bp)

	@app.get("/")
	@app.get("/index")
	def index():
		return render_template("index.html")

	@app.errorhandler(404)
	def not_found(_err):
		return render_template("404.html"), 404

	return app

if __name__ == '__main__':
	app = create_app()
	app.run(debug=True)
