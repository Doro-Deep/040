"""
应用初始化文件
创建Flask应用实例，初始化数据库和登录管理
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

# 初始化扩展
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录以访问此页面。'

def create_app(config_name='default'):
    """
    应用工厂函数
    根据配置名称创建Flask应用实例
    """
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)
    
    # 注册蓝图
    from app.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from app.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.analysis import analysis as analysis_blueprint
    app.register_blueprint(analysis_blueprint, url_prefix='/analysis')
    
    from app.data_management import data_management as data_management_blueprint
    app.register_blueprint(data_management_blueprint, url_prefix='/data')
    
    # 创建数据库表（如果不存在）
    with app.app_context():
        db.create_all()
        # 创建默认管理员账户
        from app.models import User
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin',
                name='系统管理员'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('默认管理员账户已创建: admin / admin123')
    
    return app

# 导入用户加载函数
from app.models import User

@login_manager.user_loader
def load_user(user_id):
    """
    Flask-Login用户加载回调函数
    根据用户ID加载用户对象
    """
    return User.query.get(int(user_id))
