# website/__init__.py

from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# ------------------------------------------------------------------
# Configuration globale
# ------------------------------------------------------------------
DB_NAME = "database.sqlite3"

# Instances globales des extensions
db = SQLAlchemy()
login_manager = LoginManager()


# ------------------------------------------------------------------
# Fonction de création de l'application (Factory Pattern)
# ------------------------------------------------------------------
def create_app():
    app = Flask(__name__)

    # --------------------- Configuration ---------------------
    app.config['SECRET_KEY'] = 'your_secret_key'  # À changer en production !
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_NAME}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Bonne pratique
    app.config['DEBUG'] = True  # À mettre à False en production

    # Liste blanche des emails admin
    app.config['ADMIN_EMAILS'] = ['admin@example.com']

    # --------------------- Initialisation des extensions ---------------------
    db.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'  # Redirection si non connecté

    # --------------------- Import des modèles (nécessaire pour user_loader) ---------------------
    from .models import Customer, Product, Cart, Order

    # --------------------- Gestionnaire d'erreur 404 ---------------------
    @app.errorhandler(404)
    def page_not_found(error):
        app.logger.warning(f"404 error: {error}")
        return render_template('404.html'), 404

    # --------------------- Chargement de l'utilisateur (Flask-Login) ---------------------
    @login_manager.user_loader
    def load_user(user_id):
        app.logger.debug(f"Loading user with id={user_id}")
        try:
            return Customer.query.get(int(user_id))
        except Exception as e:
            app.logger.error(f"Error loading user {user_id}: {e}")
            return None

    # --------------------- Import des blueprints (après l'app pour éviter les imports circulaires) ---------------------
    from .views import views
    from .auth import auth
    from .admin import admin

    # --------------------- Enregistrement des blueprints ---------------------
        # --------------------- Enregistrement des blueprints avec log ---------------------
    try:
        app.register_blueprint(views, url_prefix='/')
        print("✓ Blueprint 'views' enregistré avec succès (préfixe '/')")
    except Exception as e:
        print(f"✗ Erreur lors de l'enregistrement de 'views': {e}")

    try:
        app.register_blueprint(auth, url_prefix='/auth')
        print("✓ Blueprint 'auth' enregistré")
    except Exception as e:
        print(f"✗ Erreur auth: {e}")

    try:
        app.register_blueprint(admin, url_prefix='/admin')
        print("✓ Blueprint 'admin' enregistré")
    except Exception as e:
        print(f"✗ Erreur admin: {e}")

    # --------------------- Création de la base de données si elle n'existe pas ---------------------
    with app.app_context():
        db.create_all()  # Crée les tables si elles n'existent pas
        print("Base de données vérifiée/créée avec succès.")
        
        # --------------------- Route de test directe (pour diagnostiquer) ---------------------
    @app.route('/debug-test')
    def debug_test():
        return "<h1 style='color: lime; background: navy; padding: 50px; text-align: center;'>\
                ROUTE DIRECTE SUR L'APP → ÇA MARCHE !</h1><p>Blueprint views enregistré ?</p>"

    return app