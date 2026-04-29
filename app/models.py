"""
数据库模型定义
包含系统所需的所有数据模型
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db

class User(UserMixin, db.Model):
    """
    用户模型
    用于系统登录和权限管理
    角色分为：admin(管理员), teacher(教师), student(学生)
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True, nullable=False)
    email = db.Column(db.String(120), unique=True, index=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    name = db.Column(db.String(64), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    student_profile = db.relationship('Student', backref='user', uselist=False)
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role):
        """检查用户角色"""
        return self.role == role
    
    def __repr__(self):
        return f'<User {self.username}>'

class Student(db.Model):
    """
    学生信息模型
    存储学生的详细信息
    """
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.String(20), unique=True, index=True, nullable=False)  # 学号
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name = db.Column(db.String(64), nullable=False)
    gender = db.Column(db.String(10))
    birth_date = db.Column(db.Date)
    class_name = db.Column(db.String(64))
    major = db.Column(db.String(128))
    college = db.Column(db.String(128))
    grade = db.Column(db.String(20))  # 年级
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    address = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    enrollments = db.relationship('Enrollment', backref='student', lazy='dynamic')
    grades = db.relationship('Grade', backref='student', lazy='dynamic')
    attendances = db.relationship('Attendance', backref='student', lazy='dynamic')
    homework_submissions = db.relationship('HomeworkSubmission', backref='student', lazy='dynamic')
    warnings = db.relationship('WarningRecord', backref='student', lazy='dynamic')
    
    def __repr__(self):
        return f'<Student {self.student_id} - {self.name}>'

class Course(db.Model):
    """
    课程模型
    存储课程的基本信息
    """
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, index=True, nullable=False)  # 课程代码
    course_name = db.Column(db.String(128), nullable=False)
    credits = db.Column(db.Float, nullable=False)  # 学分
    hours = db.Column(db.Integer)  # 学时
    teacher_name = db.Column(db.String(64))
    department = db.Column(db.String(128))
    semester = db.Column(db.String(20))  # 学期
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    enrollments = db.relationship('Enrollment', backref='course', lazy='dynamic')
    grades = db.relationship('Grade', backref='course', lazy='dynamic')
    attendances = db.relationship('Attendance', backref='course', lazy='dynamic')
    homeworks = db.relationship('Homework', backref='course', lazy='dynamic')
    knowledge_points = db.relationship('KnowledgePoint', backref='course', lazy='dynamic')
    
    def __repr__(self):
        return f'<Course {self.course_code} - {self.course_name}>'

class Enrollment(db.Model):
    """
    选课记录模型
    关联学生和课程
    """
    __tablename__ = 'enrollments'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    enroll_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # active, dropped, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 联合唯一约束
    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', name='_student_course_uc'),
    )
    
    def __repr__(self):
        return f'<Enrollment student_id={self.student_id} course_id={self.course_id}>'

class Grade(db.Model):
    """
    成绩模型
    存储学生的课程成绩
    """
    __tablename__ = 'grades'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    regular_score = db.Column(db.Float)  # 平时成绩
    midterm_score = db.Column(db.Float)  # 期中成绩
    final_score = db.Column(db.Float)  # 期末成绩
    total_score = db.Column(db.Float)  # 总成绩
    gpa = db.Column(db.Float)  # 绩点
    score_level = db.Column(db.String(20))  # 成绩等级：优秀、良好、中等、及格、不及格
    exam_date = db.Column(db.Date)
    semester = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 联合唯一约束
    __table_args__ = (
        db.UniqueConstraint('student_id', 'course_id', 'semester', name='_student_course_semester_uc'),
    )
    
    def calculate_total_score(self, regular_weight=0.3, midterm_weight=0.3, final_weight=0.4):
        """
        根据权重计算总成绩
        权重默认为：平时30%，期中30%，期末40%
        """
        scores = []
        weights = []
        
        if self.regular_score is not None:
            scores.append(self.regular_score * regular_weight)
            weights.append(regular_weight)
        
        if self.midterm_score is not None:
            scores.append(self.midterm_score * midterm_weight)
            weights.append(midterm_weight)
        
        if self.final_score is not None:
            scores.append(self.final_score * final_weight)
            weights.append(final_weight)
        
        if scores:
            total_weight = sum(weights)
            if total_weight > 0:
                self.total_score = sum(scores) / total_weight
            else:
                self.total_score = sum(scores)
        
        return self.total_score
    
    def calculate_gpa(self):
        """
        根据总成绩计算绩点
        标准：
        90-100: 4.0
        85-89: 3.7
        82-84: 3.3
        78-81: 3.0
        75-77: 2.7
        72-74: 2.3
        68-71: 2.0
        64-67: 1.5
        60-63: 1.0
        <60: 0
        """
        if self.total_score is None:
            return None
        
        score = self.total_score
        
        if score >= 90:
            self.gpa = 4.0
        elif score >= 85:
            self.gpa = 3.7
        elif score >= 82:
            self.gpa = 3.3
        elif score >= 78:
            self.gpa = 3.0
        elif score >= 75:
            self.gpa = 2.7
        elif score >= 72:
            self.gpa = 2.3
        elif score >= 68:
            self.gpa = 2.0
        elif score >= 64:
            self.gpa = 1.5
        elif score >= 60:
            self.gpa = 1.0
        else:
            self.gpa = 0.0
        
        return self.gpa
    
    def get_score_level(self):
        """
        根据总成绩确定成绩等级
        """
        if self.total_score is None:
            return None
        
        score = self.total_score
        
        if score >= 90:
            self.score_level = '优秀'
        elif score >= 80:
            self.score_level = '良好'
        elif score >= 70:
            self.score_level = '中等'
        elif score >= 60:
            self.score_level = '及格'
        else:
            self.score_level = '不及格'
        
        return self.score_level
    
    def __repr__(self):
        return f'<Grade student_id={self.student_id} course_id={self.course_id} score={self.total_score}>'

class Attendance(db.Model):
    """
    签到模型
    存储学生的签到记录
    """
    __tablename__ = 'attendances'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    attendance_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # present(出勤), absent(缺勤), late(迟到), leave(请假)
    class_period = db.Column(db.Integer)  # 第几节课
    duration = db.Column(db.Integer)  # 学习时长（分钟）
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Attendance student_id={self.student_id} date={self.attendance_date} status={self.status}>'

class Homework(db.Model):
    """
    作业模型
    存储教师发布的作业信息
    """
    __tablename__ = 'homeworks'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    publish_date = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    max_score = db.Column(db.Float, default=100.0)
    weight = db.Column(db.Float, default=1.0)  # 权重
    status = db.Column(db.String(20), default='active')  # active, closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    submissions = db.relationship('HomeworkSubmission', backref='homework', lazy='dynamic')
    
    def __repr__(self):
        return f'<Homework {self.title}>'

class HomeworkSubmission(db.Model):
    """
    作业提交模型
    存储学生提交的作业信息
    """
    __tablename__ = 'homework_submissions'
    
    id = db.Column(db.Integer, primary_key=True)
    homework_id = db.Column(db.Integer, db.ForeignKey('homeworks.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    submit_time = db.Column(db.DateTime, default=datetime.utcnow)
    content = db.Column(db.Text)
    file_path = db.Column(db.String(256))
    score = db.Column(db.Float)
    feedback = db.Column(db.Text)
    is_late = db.Column(db.Boolean, default=False)  # 是否迟交
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 联合唯一约束
    __table_args__ = (
        db.UniqueConstraint('homework_id', 'student_id', name='_homework_student_uc'),
    )
    
    def __repr__(self):
        return f'<HomeworkSubmission homework_id={self.homework_id} student_id={self.student_id}>'

class KnowledgePoint(db.Model):
    """
    知识点模型
    存储课程涉及的知识点
    """
    __tablename__ = 'knowledge_points'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    parent_id = db.Column(db.Integer, db.ForeignKey('knowledge_points.id'))  # 父知识点（用于构建知识体系）
    difficulty = db.Column(db.String(20))  # 难度：easy, medium, hard
    importance = db.Column(db.String(20))  # 重要性：low, medium, high
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    children = db.relationship('KnowledgePoint', backref=db.backref('parent', remote_side=[id]))
    mastery_records = db.relationship('KnowledgeMastery', backref='knowledge_point', lazy='dynamic')
    
    def __repr__(self):
        return f'<KnowledgePoint {self.name}>'

class KnowledgeMastery(db.Model):
    """
    知识点掌握度模型
    存储学生对各个知识点的掌握情况
    """
    __tablename__ = 'knowledge_mastery'
    
    id = db.Column(db.Integer, primary_key=True)
    knowledge_point_id = db.Column(db.Integer, db.ForeignKey('knowledge_points.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    mastery_score = db.Column(db.Float, default=0.0)  # 掌握度分数 0-100
    mastery_level = db.Column(db.String(20))  # 掌握等级：未掌握, 初步掌握, 基本掌握, 熟练掌握
    practice_count = db.Column(db.Integer, default=0)  # 练习次数
    correct_count = db.Column(db.Integer, default=0)  # 正确次数
    last_practice_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 联合唯一约束
    __table_args__ = (
        db.UniqueConstraint('knowledge_point_id', 'student_id', name='_knowledge_student_uc'),
    )
    
    def update_mastery(self, is_correct):
        """
        根据练习结果更新掌握度
        """
        self.practice_count += 1
        if is_correct:
            self.correct_count += 1
        
        # 计算掌握度分数
        if self.practice_count > 0:
            accuracy = self.correct_count / self.practice_count
            
            # 根据练习次数和正确率计算掌握度
            # 练习次数越多，权重越大
            practice_weight = min(self.practice_count / 5.0, 1.0)
            self.mastery_score = (accuracy * 100) * practice_weight + (1 - practice_weight) * 50
        
        # 确定掌握等级
        if self.mastery_score >= 80:
            self.mastery_level = '熟练掌握'
        elif self.mastery_score >= 60:
            self.mastery_level = '基本掌握'
        elif self.mastery_score >= 40:
            self.mastery_level = '初步掌握'
        else:
            self.mastery_level = '未掌握'
        
        self.last_practice_date = datetime.utcnow()
        
        return self.mastery_score
    
    def __repr__(self):
        return f'<KnowledgeMastery student_id={self.student_id} knowledge_point_id={self.knowledge_point_id} score={self.mastery_score}>'

class WarningRecord(db.Model):
    """
    预警记录模型
    存储学生的学业预警信息
    """
    __tablename__ = 'warning_records'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    warning_type = db.Column(db.String(50), nullable=False)  # grade(成绩), attendance(考勤), homework(作业), overall(综合)
    warning_level = db.Column(db.String(20), nullable=False)  # high(高风险), medium(中风险), low(低风险)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'))  # 关联的课程（可选）
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    suggestion = db.Column(db.Text)  # 建议措施
    is_read = db.Column(db.Boolean, default=False)  # 是否已读
    is_resolved = db.Column(db.Boolean, default=False)  # 是否已解决
    resolved_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<WarningRecord student_id={self.student_id} type={self.warning_type} level={self.warning_level}>'

class DataImportLog(db.Model):
    """
    数据导入日志模型
    记录数据导入的历史
    """
    __tablename__ = 'data_import_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    data_type = db.Column(db.String(50), nullable=False)  # student, course, grade, attendance, homework
    file_name = db.Column(db.String(256), nullable=False)
    file_path = db.Column(db.String(512))
    total_records = db.Column(db.Integer, default=0)
    success_records = db.Column(db.Integer, default=0)
    failed_records = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<DataImportLog type={self.data_type} file={self.file_name}>'
