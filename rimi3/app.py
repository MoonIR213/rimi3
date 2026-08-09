import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix
from config import Config
from utils.db import close_db, init_db

# Import Routes
from routes.auth import auth_bp
from routes.customer import customer_bp
from routes.partner import partner_bp
from routes.admin import admin_bp

app = Flask(__name__)
app.config.from_object(Config)

# دعم التعامل مع النوابض العكسية (Nginx / Cloudflare) للاستضافات الحقيقية
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

# Initialize app directories and DB
Config.init_app(app)
init_db()

# Setup Logging
handler = RotatingFileHandler(Config.LOG_FILE, maxBytes=10000000, backupCount=5, encoding='utf-8')
handler.setFormatter(logging.Formatter('[%(asctime)s] %(levelname)s in %(module)s: %(message)s'))
handler.setLevel(logging.INFO)
app.logger.addHandler(handler)

# Register Teardown
app.teardown_appcontext(close_db)

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(customer_bp)
app.register_blueprint(partner_bp)
app.register_blueprint(admin_bp)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('errors/500.html'), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)