"""
配置文件
包含应用程序的所有配置参数
"""

import os

class Config:
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'student_analysis_system_secret_key_2024'
    
    # 数据库配置 - 使用SQLite便于本地运行
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'student_system.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 上传文件配置
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大16MB
    ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
    
    # 报表导出配置
    REPORT_FOLDER = os.path.join(basedir, 'reports')
    
    # 会话配置
    PERMANENT_SESSION_LIFETIME = 1800  # 30分钟
    
    # 预警阈值配置
    WARNING_THRESHOLD = {
        'fail_grade': 60,  # 不及格分数
        'high_risk_attendance': 0.7,  # 高风险出勤率（低于70%）
        'medium_risk_attendance': 0.8,  # 中风险出勤率（低于80%）
        'high_risk_homework': 0.6,  # 高风险作业完成率（低于60%）
        'medium_risk_homework': 0.75,  # 中风险作业完成率（低于75%）
    }

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'test.db')

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
