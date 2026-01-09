from flask import Flask
from flask_login import LoginManager
from mongoengine import connect
import os


def create_app(config_name='development'):
    app = Flask(__name__)
    
    from config import config
    app.config.from_object(config[config_name])
    
    try:
        connect(host=app.config['MONGODB_URI'])
        app.logger.info('Successfully connected to MongoDB')
    except Exception as e:
        app.logger.error(f'Failed to connect to MongoDB: {str(e)}')
    
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        try:
            return User.objects(id=user_id).first()
        except:
            return None
    
    
    
    
    from app.routes.auth_routes import auth_bp
    from app.routes.student_routes import student_bp
    from app.routes.alumni_routes import alumni_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.message_routes import messages_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(alumni_bp, url_prefix='/alumni')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(messages_bp, url_prefix='/messages')
    
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    return app
