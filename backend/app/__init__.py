from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from config import config

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()


def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    db.init_app(app)
    CORS(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    
    # 注册蓝图
    from app.routes import auth, words, learning, review, checkin, pk, forum, search
    app.register_blueprint(auth.bp, url_prefix='/api/auth')
    app.register_blueprint(words.bp, url_prefix='/api/words')
    app.register_blueprint(learning.bp, url_prefix='/api/learning')
    app.register_blueprint(review.bp, url_prefix='/api/review')
    app.register_blueprint(checkin.bp, url_prefix='/api/checkin')
    app.register_blueprint(pk.bp, url_prefix='/api/pk')
    app.register_blueprint(forum.bp, url_prefix='/api/forum')
    app.register_blueprint(search.bp, url_prefix='/api/search')
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        # 初始化示例数据
        from app.utils.init_data import init_sample_words
        init_sample_words()
    
    return app

