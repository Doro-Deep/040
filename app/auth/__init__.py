"""
认证蓝图
处理用户登录、登出、注册等认证相关功能
"""

from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from app import db
from app.models import User, Student
from functools import wraps

auth = Blueprint('auth', __name__)

def role_required(*roles):
    """
    权限装饰器
    用于限制特定角色才能访问的路由
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('请先登录以访问此页面。', 'warning')
                return redirect(url_for('auth.login'))
            if current_user.role not in roles:
                flash('您没有权限访问此页面。', 'danger')
                return redirect(url_for('main.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth.route('/login', methods=['GET', 'POST'])
def login():
    """
    用户登录
    """
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            session.permanent = True
            
            # 根据角色设置不同的欢迎消息
            if user.role == 'admin':
                flash(f'欢迎回来，管理员 {user.name}！', 'success')
            elif user.role == 'teacher':
                flash(f'欢迎回来，{user.name}老师！', 'success')
            else:
                flash(f'欢迎回来，{user.name}同学！', 'success')
            
            # 重定向到请求的页面或首页
            next_page = request.args.get('next')
            return redirect(next_page or url_for('main.index'))
        else:
            flash('用户名或密码错误。', 'danger')
    
    return render_template('auth/login.html')

@auth.route('/logout')
@login_required
def logout():
    """
    用户登出
    """
    logout_user()
    flash('您已成功登出。', 'info')
    return redirect(url_for('auth.login'))

@auth.route('/register', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def register():
    """
    用户注册（仅管理员可访问）
    """
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'student')
        name = request.form.get('name')
        
        # 检查用户名和邮箱是否已存在
        if User.query.filter_by(username=username).first():
            flash('用户名已存在，请选择其他用户名。', 'danger')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册，请使用其他邮箱。', 'danger')
            return redirect(url_for('auth.register'))
        
        # 创建新用户
        user = User(
            username=username,
            email=email,
            role=role,
            name=name
        )
        user.set_password(password)
        
        try:
            db.session.add(user)
            
            # 如果是学生角色，同时创建学生信息
            if role == 'student':
                student_id = request.form.get('student_id')
                if student_id:
                    student = Student(
                        student_id=student_id,
                        name=name,
                        user_id=user.id
                    )
                    db.session.add(student)
            
            db.session.commit()
            flash(f'用户 {name} 创建成功！', 'success')
            return redirect(url_for('auth.user_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'创建用户失败：{str(e)}', 'danger')
            return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html')

@auth.route('/users')
@login_required
@role_required('admin')
def user_list():
    """
    用户列表（仅管理员可访问）
    """
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('auth/user_list.html', users=users)

@auth.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def edit_user(user_id):
    """
    编辑用户信息（仅管理员可访问）
    """
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        user.username = request.form.get('username', user.username)
        user.email = request.form.get('email', user.email)
        user.role = request.form.get('role', user.role)
        user.name = request.form.get('name', user.name)
        
        # 如果提供了新密码，则更新密码
        new_password = request.form.get('new_password')
        if new_password:
            user.set_password(new_password)
        
        try:
            db.session.commit()
            flash('用户信息更新成功！', 'success')
            return redirect(url_for('auth.user_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'更新用户信息失败：{str(e)}', 'danger')
            return redirect(url_for('auth.edit_user', user_id=user_id))
    
    return render_template('auth/edit_user.html', user=user)

@auth.route('/user/<int:user_id>/delete', methods=['POST'])
@login_required
@role_required('admin')
def delete_user(user_id):
    """
    删除用户（仅管理员可访问）
    """
    user = User.query.get_or_404(user_id)
    
    # 禁止删除自己
    if user.id == current_user.id:
        flash('不能删除当前登录的用户。', 'danger')
        return redirect(url_for('auth.user_list'))
    
    try:
        db.session.delete(user)
        db.session.commit()
        flash(f'用户 {user.name} 已删除。', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'删除用户失败：{str(e)}', 'danger')
    
    return redirect(url_for('auth.user_list'))

@auth.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """
    个人资料页面
    """
    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name)
        current_user.email = request.form.get('email', current_user.email)
        
        # 如果提供了新密码，则更新密码
        new_password = request.form.get('new_password')
        if new_password:
            # 验证旧密码
            old_password = request.form.get('old_password')
            if current_user.check_password(old_password):
                current_user.set_password(new_password)
                flash('密码更新成功！', 'success')
            else:
                flash('旧密码错误，密码未更新。', 'danger')
                return redirect(url_for('auth.profile'))
        
        try:
            db.session.commit()
            flash('个人资料更新成功！', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'更新个人资料失败：{str(e)}', 'danger')
        
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/profile.html', user=current_user)
