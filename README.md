# 学生学业数据多维度分析与预警系统

基于Python Flask开发的学生学业数据多维度分析与预警系统，整合选课、成绩、签到、作业多源数据，提供全面的学业数据分析和预警功能。

---

## 功能特性

### 1. 多源数据管理
- **学生数据管理**：导入、查看、导出学生基本信息
- **课程数据管理**：管理课程信息，支持批量导入
- **成绩数据管理**：支持平时、期中、期末成绩录入，自动计算总成绩和绩点
- **签到数据管理**：记录学生签到状态和学习时长
- **作业数据管理**：管理作业发布和提交记录

### 2. 成绩趋势分析
- 按学期/课程分析成绩变化趋势
- 成绩分布统计（优秀、良好、中等、及格、不及格）
- 平均分、最高分、最低分统计
- 通过率、优秀率计算

### 3. 挂科风险预警
- 基于成绩、出勤率、作业完成率的综合风险评估
- 三级预警机制：高风险、中风险、低风险
- 自动风险检测和预警生成
- 预警状态跟踪和处理

### 4. 学习时长统计
- 基于签到记录的学习时长统计
- 日均学习时长计算
- 按课程/日期的学习时长分析
- 学习时间分布可视化

### 5. 知识点掌握度评估
- 知识点体系管理
- 基于练习和测试的掌握度计算
- 掌握等级划分（未掌握、初步掌握、基本掌握、熟练掌握）
- 知识点薄弱环节识别

### 6. 数据脱敏处理
- 姓名脱敏（保留首尾字，中间用*代替）
- 手机号、邮箱、身份证号脱敏
- 学号、地址等敏感信息保护
- 报表导出时自动脱敏

### 7. 报表生成与导出
- **学生个人报表**：包含成绩、出勤、预警、作业等综合信息
- **课程分析报表**：课程整体成绩分布、出勤统计、知识点掌握
- **预警分析报表**：预警统计、风险学生分析、预警明细
- 支持Excel格式导出（.xlsx）

### 8. 权限分级管理
- **管理员**：系统全部权限，包括用户管理、数据管理、数据分析
- **教师**：查看学生数据、数据分析、预警管理、报表生成
- **学生**：查看个人学业数据、个人预警、学习时长统计

---

## 技术栈

### 后端技术
- **Python 3.8+**
- **Flask 3.0** - Web框架
- **Flask-SQLAlchemy 3.1** - ORM框架
- **Flask-Login 0.6** - 用户认证
- **Werkzeug 3.0** - 密码加密
- **SQLite** - 数据库（便于本地运行）

### 数据处理
- **Pandas 2.1** - 数据处理和分析
- **NumPy 1.26** - 数值计算
- **OpenPyXL 3.1** - Excel文件读写

### 前端技术
- **Bootstrap 5.3** - CSS框架
- **Chart.js** - 图表可视化
- **Font Awesome 6.4** - 图标库
- **jQuery 3.7** - JavaScript库

---

## 项目结构

```
student_analysis_system/
├── app/                            # 应用主目录
│   ├── __init__.py                # 应用初始化
│   ├── models.py                  # 数据库模型
│   │
│   ├── auth/                      # 认证模块
│   │   └── __init__.py            # 登录、登出、注册、用户管理
│   │
│   ├── main/                      # 主模块
│   │   └── __init__.py            # 首页、仪表板
│   │
│   ├── analysis/                  # 数据分析模块
│   │   └── __init__.py            # 成绩分析、预警分析、报表生成
│   │
│   ├── data_management/           # 数据管理模块
│   │   └── __init__.py            # 数据导入导出、数据列表管理
│   │
│   ├── utils/                     # 工具模块
│   │   ├── __init__.py
│   │   ├── analysis.py            # 数据分析工具函数
│   │   ├── data_import.py         # 数据导入工具
│   │   ├── data_export.py         # 数据导出工具
│   │   ├── data_masking.py        # 数据脱敏工具
│   │   └── report_generator.py    # 报表生成工具
│   │
│   └── templates/                 # HTML模板
│       ├── base.html              # 基础模板
│       │
│       ├── auth/                  # 认证相关模板
│       │   ├── login.html         # 登录页
│       │   ├── register.html      # 注册页
│       │   ├── user_list.html     # 用户列表
│       │   ├── edit_user.html     # 编辑用户
│       │   └── profile.html       # 个人资料
│       │
│       ├── main/                  # 主页面模板
│       │   ├── admin_dashboard.html    # 管理员仪表板
│       │   ├── teacher_dashboard.html  # 教师仪表板
│       │   └── student_dashboard.html  # 学生仪表板
│       │
│       ├── data_management/       # 数据管理模板
│       │   ├── index.html         # 数据管理首页
│       │   └── students.html      # 学生列表
│       │
│       └── analysis/              # 数据分析模板
│           ├── grade_analysis.html   # 成绩分析
│           ├── warning_analysis.html # 预警分析
│           └── reports.html          # 报表生成
│
├── config.py                      # 配置文件
├── requirements.txt               # 依赖包列表
├── run.py                         # 应用入口
├── README.md                      # 项目说明文档
│
├── uploads/                       # 上传文件目录（运行时自动创建）
├── reports/                       # 报表导出目录（运行时自动创建）
└── student_system.db              # SQLite数据库文件（运行时自动创建）
```

---

## 安装步骤

### 1. 环境准备

确保已安装以下软件：
- Python 3.8 或更高版本
- pip（Python包管理器）

### 2. 安装依赖包

在项目根目录下执行：

```bash
pip install -r requirements.txt
```

或手动安装主要依赖：

```bash
pip install Flask==3.0.0
pip install Flask-SQLAlchemy==3.1.1
pip install Flask-Login==0.6.3
pip install pandas==2.1.3
pip install numpy==1.26.2
pip install openpyxl==3.1.2
pip install bcrypt==4.1.1
```

### 3. 数据库初始化

首次运行时系统会自动创建数据库和默认管理员账户。

---

## 运行方法

### 方法一：直接运行

```bash
python run.py
```

### 方法二：使用Flask命令

```bash
# Windows
set FLASK_APP=run.py
set FLASK_ENV=development
flask run

# Linux/Mac
export FLASK_APP=run.py
export FLASK_ENV=development
flask run
```

### 方法三：使用命令行工具初始化数据

```bash
# 创建测试数据（可选，用于演示）
flask create-test-data

# 初始化数据库
flask init-db

# 创建管理员账户
flask create-admin
```

### 访问系统

启动成功后，在浏览器中访问：

```
http://localhost:5000
```

---

## 默认账户

### 管理员账户
- **用户名**: `admin`
- **密码**: `admin123`

### 测试数据账户（执行`flask create-test-data`后）
- **教师**: `teacher` / `teacher123`
- **学生**: `student` / `student123`

> ⚠️ **安全提示**：首次登录后请立即修改默认密码！

---

## 使用说明

### 1. 数据导入

系统支持从CSV或Excel文件导入数据。

#### 支持的数据类型

##### 学生数据格式
| 列名（中文） | 列名（英文） | 必填 | 说明 |
|-------------|-------------|------|------|
| 学号 | student_id | 是 | 学生学号 |
| 姓名 | name | 是 | 学生姓名 |
| 性别 | gender | 否 | 男/女 |
| 班级 | class_name | 否 | 班级名称 |
| 专业 | major | 否 | 专业名称 |
| 学院 | college | 否 | 学院名称 |
| 年级 | grade | 否 | 年级 |

##### 课程数据格式
| 列名（中文） | 列名（英文） | 必填 | 说明 |
|-------------|-------------|------|------|
| 课程代码 | course_code | 是 | 课程代码 |
| 课程名称 | course_name | 是 | 课程名称 |
| 学分 | credits | 是 | 学分数 |
| 授课教师 | teacher_name | 否 | 教师姓名 |
| 学期 | semester | 否 | 学期（如：2024-2025-1） |

##### 成绩数据格式
| 列名（中文） | 列名（英文） | 必填 | 说明 |
|-------------|-------------|------|------|
| 学号 | student_id | 是 | 学生学号 |
| 课程代码 | course_code | 是 | 课程代码 |
| 平时成绩 | regular_score | 否 | 平时成绩（0-100） |
| 期中成绩 | midterm_score | 否 | 期中成绩（0-100） |
| 期末成绩 | final_score | 否 | 期末成绩（0-100） |
| 总成绩 | total_score | 否 | 总成绩（不填则自动计算） |
| 学期 | semester | 否 | 学期 |

> 成绩计算规则：平时30% + 期中30% + 期末40%

##### 签到数据格式
| 列名（中文） | 列名（英文） | 必填 | 说明 |
|-------------|-------------|------|------|
| 学号 | student_id | 是 | 学生学号 |
| 课程代码 | course_code | 是 | 课程代码 |
| 签到日期 | attendance_date | 是 | 日期（如：2024-01-01） |
| 签到状态 | status | 否 | present/absent/late/leave 或 出勤/缺勤/迟到/请假 |
| 学习时长 | duration | 否 | 分钟数 |

#### 导入步骤

1. 登录系统（管理员或教师账户）
2. 点击左侧菜单「数据管理」
3. 选择要导入的数据类型（学生/课程/成绩/签到）
4. 点击「导入」按钮，选择CSV或Excel文件
5. 系统会显示导入结果（成功/失败数量）

### 2. 成绩分析

1. 点击左侧菜单「成绩分析」
2. 可按课程和学期筛选
3. 查看统计卡片：学生人数、平均分、通过率、优秀率
4. 查看成绩分布图和各分数段人数统计

### 3. 预警分析

1. 点击左侧菜单「预警分析」
2. 查看预警统计卡片：高/中/低风险预警数量
3. 查看风险学生列表和详细风险因素
4. 可按级别、类型、解决状态筛选
5. 点击「标记解决」处理预警

### 4. 报表生成

1. 点击左侧菜单「报表生成」
2. 选择报表类型：
   - **学生个人报表**：选择学生后生成
   - **课程分析报表**：选择课程后生成
   - **预警分析报表**：直接生成全系统预警报表
3. 点击生成按钮，报表自动下载

---

## 数据库设计

### 核心数据表

#### 1. users（用户表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| username | String(64) | 用户名（唯一） |
| email | String(120) | 邮箱（唯一） |
| password_hash | String(128) | 密码哈希 |
| role | String(20) | 角色：admin/teacher/student |
| name | String(64) | 姓名 |
| created_at | DateTime | 创建时间 |

#### 2. students（学生表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| student_id | String(20) | 学号（唯一） |
| name | String(64) | 姓名 |
| gender | String(10) | 性别 |
| class_name | String(64) | 班级 |
| major | String(128) | 专业 |
| college | String(128) | 学院 |

#### 3. courses（课程表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| course_code | String(20) | 课程代码（唯一） |
| course_name | String(128) | 课程名称 |
| credits | Float | 学分 |
| teacher_name | String(64) | 授课教师 |
| department | String(128) | 所属院系 |
| semester | String(20) | 学期 |

#### 4. grades（成绩表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| student_id | Integer | 学生ID（外键） |
| course_id | Integer | 课程ID（外键） |
| regular_score | Float | 平时成绩 |
| midterm_score | Float | 期中成绩 |
| final_score | Float | 期末成绩 |
| total_score | Float | 总成绩 |
| gpa | Float | 绩点 |
| score_level | String(20) | 成绩等级 |

#### 5. attendances（签到表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| student_id | Integer | 学生ID |
| course_id | Integer | 课程ID |
| attendance_date | Date | 签到日期 |
| status | String(20) | 状态：present/absent/late/leave |
| duration | Integer | 学习时长（分钟） |

#### 6. warning_records（预警记录表）
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| student_id | Integer | 学生ID |
| warning_type | String(50) | 类型：grade/attendance/homework/overall |
| warning_level | String(20) | 级别：high/medium/low |
| title | String(200) | 标题 |
| description | Text | 描述 |
| suggestion | Text | 建议措施 |
| is_resolved | Boolean | 是否已解决 |

---

## 权限说明

### 管理员权限
- ✅ 用户管理（添加、编辑、删除用户）
- ✅ 数据管理（导入、导出、查看所有数据）
- ✅ 成绩分析（所有课程、所有学生）
- ✅ 预警分析（查看和处理所有预警）
- ✅ 学习时长统计（全局统计）
- ✅ 知识点掌握度评估（全局分析）
- ✅ 报表生成（所有类型报表）

### 教师权限
- ✅ 数据管理（导入、导出、查看数据）
- ✅ 成绩分析
- ✅ 预警分析（查看和处理预警）
- ✅ 学习时长统计
- ✅ 知识点掌握度评估
- ✅ 报表生成
- ❌ 用户管理（无权限）

### 学生权限
- ✅ 查看个人学业数据
- ✅ 查看个人成绩
- ✅ 查看个人预警记录
- ✅ 查看个人学习时长
- ✅ 查看个人知识点掌握度
- ❌ 数据管理（无权限）
- ❌ 其他用户数据（无权限）

---

## 数据脱敏规则

系统会自动对敏感数据进行脱敏处理：

| 数据类型 | 脱敏规则 | 示例 |
|---------|---------|------|
| 姓名 | 保留首尾字，中间用* | 张三 → 张*，李四光 → 李*光 |
| 手机号 | 保留前3后4，中间* | 13812345678 → 138****5678 |
| 邮箱 | 保留前2位，其余* | zhangsan@example.com → zh******@example.com |
| 身份证号 | 保留前6后4，中间* | 110101199001011234 → 110101********1234 |
| 学号 | 保留前2后2，中间* | 2024001001 → 20********01 |
| 地址 | 保留省市区，其余* | 北京市朝阳区建国路88号 → 北京市朝阳区*** |

---

## 常见问题

### Q1: 运行时提示"ModuleNotFoundError"
**A**: 请确保已安装所有依赖包：
```bash
pip install -r requirements.txt
```

### Q2: 如何修改默认管理员密码？
**A**: 
1. 使用管理员账户登录
2. 点击右上角头像 → 「个人资料」
3. 输入原密码和新密码
4. 点击「保存修改」

或使用Flask Shell：
```bash
flask shell
>>> from app import db
>>> from app.models import User
>>> admin = User.query.filter_by(username='admin').first()
>>> admin.set_password('新密码')
>>> db.session.commit()
```

### Q3: 导入数据时提示"学号不存在"
**A**: 导入成绩或签到数据前，需要先导入学生数据。请确保：
1. 已先导入学生数据
2. 学号格式完全匹配（无空格、大小写一致）

### Q4: 支持哪些Excel格式？
**A**: 支持：
- Excel 2007+ (.xlsx)
- Excel 97-2003 (.xls)
- CSV文件 (.csv，建议使用UTF-8编码)

### Q5: 如何备份数据库？
**A**: 直接复制 `student_system.db` 文件即可。SQLite数据库是单文件存储。

---

## 更新日志

### v1.0.0 (2024-01-01)
- ✅ 初始版本发布
- ✅ 实现用户管理和权限系统
- ✅ 实现数据导入导出功能
- ✅ 实现成绩趋势分析
- ✅ 实现挂科风险预警
- ✅ 实现学习时长统计
- ✅ 实现知识点掌握度评估
- ✅ 实现数据脱敏处理
- ✅ 实现报表生成与导出

---

## 技术支持

如有问题，请检查：
1. Python版本是否为3.8+
2. 依赖包是否正确安装
3. 数据库文件权限是否正常

---

## 许可证

本项目仅供学习和课程作业使用。
