# 学生选课管理系统 - 数据库设计文档

## 一、项目背景

本项目是数据库管理课程的课程设计作业，旨在设计并实现一个学生选课管理系统。系统核心目标是展示数据库设计能力（ER建模、规范化、SQL使用），而非追求复杂的业务逻辑。

### 核心功能需求

| 功能模块 | 描述 |
| :--- | :--- |
| 学生管理 | 学生信息的增删改查 |
| 课程管理 | 课程信息维护（课程名、学分、教师、容量等） |
| 选课操作 | 学生选课、退课，考虑容量限制和选课冲突 |
| 成绩管理 | 录入、修改、查询学生成绩 |
| 查询统计 | 课表查询、学生名单、成绩统计等 |

---

## 二、ER图设计

### 2.1 实体与属性

| 实体 | 属性 | 说明 |
| :--- | :--- | :--- |
| **学生(Student)** | student_id, name, gender, major, grade, phone, email, created_at | 学生基本信息 |
| **教师(Teacher)** | teacher_id, name, gender, department, phone, email | 教师基本信息 |
| **课程(Course)** | course_id, course_name, credits, teacher_id, capacity, schedule, classroom | 课程基本信息 |
| **选课记录(Enrollment)** | enrollment_id, student_id, course_id, enroll_time, status | 学生选课关系 |
| **成绩(Grade)** | grade_id, student_id, course_id, score, grade_level, comment | 学生课程成绩 |

### 2.2 关系与基数

```
学生(Student) 1:N 选课记录(Enrollment)
教师(Teacher) 1:N 课程(Course)  
课程(Course) 1:N 选课记录(Enrollment)
选课记录(Enrollment) 1:1 成绩(Grade)
```

### 2.3 ER图结构

```
┌─────────────────┐      1:N       ┌──────────────────┐      1:1       ┌─────────────┐
│    Student      │◄───────────────│   Enrollment     │───────────────►│    Grade    │
├─────────────────┤                ├──────────────────┤                ├─────────────┤
│ student_id PK   │                │ enrollment_id PK │                │ grade_id PK │
│ name            │                │ student_id FK    │                │ student_id  │
│ gender          │                │ course_id FK     │                │ course_id   │
│ major           │                │ enroll_time      │                │ score       │
│ grade           │                │ status           │                │ grade_level │
│ phone           │                └──────────────────┘                │ comment     │
│ email           │                                                   └─────────────┘
│ created_at      │
└────────┬────────┘
         │
         │ 1:N
         ▼
┌─────────────────┐      N:1       ┌─────────────────┐
│    Course       │───────────────►│    Teacher      │
├─────────────────┤                ├─────────────────┤
│ course_id PK    │                │ teacher_id PK   │
│ course_name     │                │ name            │
│ credits         │                │ gender          │
│ teacher_id FK   │                │ department      │
│ capacity        │                │ phone           │
│ schedule        │                │ email           │
│ classroom       │                └─────────────────┘
└─────────────────┘
```

---

## 三、关系模式（表结构设计）

### 3.1 学生表 (students)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| student_id | TEXT | PRIMARY KEY | 学号（主键） |
| name | TEXT | NOT NULL | 姓名 |
| gender | TEXT | NOT NULL, CHECK | 性别（男/女） |
| major | TEXT | NOT NULL | 专业 |
| grade | TEXT | NOT NULL | 年级 |
| phone | TEXT | - | 联系电话 |
| email | TEXT | - | 邮箱 |
| created_at | TEXT | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

### 3.2 教师表 (teachers)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| teacher_id | TEXT | PRIMARY KEY | 教师编号（主键） |
| name | TEXT | NOT NULL | 姓名 |
| gender | TEXT | NOT NULL, CHECK | 性别（男/女） |
| department | TEXT | NOT NULL | 院系 |
| phone | TEXT | - | 联系电话 |
| email | TEXT | - | 邮箱 |

### 3.3 课程表 (courses)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| course_id | TEXT | PRIMARY KEY | 课程编号（主键） |
| course_name | TEXT | NOT NULL | 课程名称 |
| credits | REAL | NOT NULL | 学分 |
| teacher_id | TEXT | FOREIGN KEY | 授课教师编号 |
| capacity | INTEGER | NOT NULL, DEFAULT 30 | 课程容量 |
| schedule | TEXT | NOT NULL | 上课时间 |
| classroom | TEXT | - | 上课地点 |

### 3.4 选课记录表 (enrollments)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| enrollment_id | INTEGER | PRIMARY KEY AUTOINCREMENT | 选课记录ID |
| student_id | TEXT | NOT NULL, FOREIGN KEY | 学生学号 |
| course_id | TEXT | NOT NULL, FOREIGN KEY | 课程编号 |
| enroll_time | TEXT | DEFAULT CURRENT_TIMESTAMP | 选课时间 |
| status | TEXT | DEFAULT '已选', CHECK | 选课状态（已选/退课） |
| - | - | UNIQUE(student_id, course_id) | 学生不能重复选同一门课 |

### 3.5 成绩表 (grades)

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| grade_id | INTEGER | PRIMARY KEY AUTOINCREMENT | 成绩记录ID |
| student_id | TEXT | NOT NULL, FOREIGN KEY | 学生学号 |
| course_id | TEXT | NOT NULL, FOREIGN KEY | 课程编号 |
| score | REAL | CHECK(0-100) | 分数 |
| grade_level | TEXT | - | 等级（A/B/C/D/F） |
| comment | TEXT | - | 评语 |
| - | - | UNIQUE(student_id, course_id) | 同一学生同一课程只有一个成绩 |

---

## 四、规范化说明

### 4.1 第一范式（1NF）

所有字段都是原子的，没有重复组：
- 学生表：每个字段都不可再分
- 课程表：每个字段都不可再分
- 选课记录表：每个字段都不可再分
- 成绩表：每个字段都不可再分

### 4.2 第二范式（2NF）

非主键字段完全依赖主键，不存在部分依赖：
- 学生表：所有非主键字段都依赖于student_id
- 教师表：所有非主键字段都依赖于teacher_id
- 课程表：所有非主键字段都依赖于course_id
- 选课记录表：所有非主键字段都依赖于enrollment_id
- 成绩表：所有非主键字段都依赖于grade_id

### 4.3 第三范式（3NF）

非主键字段之间不存在传递依赖：
- 课程表中的teacher_id是外键，不产生传递依赖
- 选课记录表中的student_id和course_id都是外键，不产生传递依赖
- 成绩表中的student_id和course_id都是外键，不产生传递依赖

### 4.4 BCNF（Boyce-Codd范式）

所有决定因素都是候选键：
- 学生表：只有student_id一个决定因素
- 教师表：只有teacher_id一个决定因素
- 课程表：只有course_id一个决定因素
- 选课记录表：只有enrollment_id一个决定因素
- 成绩表：只有grade_id一个决定因素

---

## 五、约束设计

### 5.1 主键约束（PRIMARY KEY）

| 表名 | 主键字段 | 说明 |
| :--- | :--- | :--- |
| students | student_id | 学生唯一标识 |
| teachers | teacher_id | 教师唯一标识 |
| courses | course_id | 课程唯一标识 |
| enrollments | enrollment_id | 选课记录唯一标识 |
| grades | grade_id | 成绩记录唯一标识 |

### 5.2 外键约束（FOREIGN KEY）

| 外键表 | 外键字段 | 参考表 | 参考字段 | 级联操作 |
| :--- | :--- | :--- | :--- | :--- |
| courses | teacher_id | teachers | teacher_id | CASCADE |
| enrollments | student_id | students | student_id | CASCADE |
| enrollments | course_id | courses | course_id | CASCADE |
| grades | student_id | students | student_id | CASCADE |
| grades | course_id | courses | course_id | CASCADE |

### 5.3 唯一约束（UNIQUE）

| 表名 | 约束字段 | 说明 |
| :--- | :--- | :--- |
| enrollments | (student_id, course_id) | 学生不能重复选同一门课 |
| grades | (student_id, course_id) | 同一学生同一课程只有一个成绩 |

### 5.4 检查约束（CHECK）

| 表名 | 约束字段 | 约束条件 |
| :--- | :--- | :--- |
| students | gender | IN ('男', '女') |
| teachers | gender | IN ('男', '女') |
| enrollments | status | IN ('已选', '退课') |
| grades | score | BETWEEN 0 AND 100 |

### 5.5 默认值约束（DEFAULT）

| 表名 | 字段 | 默认值 |
| :--- | :--- | :--- |
| students | created_at | CURRENT_TIMESTAMP |
| courses | capacity | 30 |
| enrollments | enroll_time | CURRENT_TIMESTAMP |
| enrollments | status | '已选' |

---

## 六、索引设计

### 6.1 索引列表

| 表名 | 索引字段 | 索引类型 | 说明 |
| :--- | :--- | :--- | :--- |
| students | name | INDEX | 加速姓名查询 |
| students | major | INDEX | 加速专业筛选 |
| teachers | name | INDEX | 加速教师查询 |
| courses | course_name | INDEX | 加速课程名称查询 |
| courses | teacher_id | INDEX | 加速按教师查询课程 |
| enrollments | student_id | INDEX | 加速学生选课记录查询 |
| enrollments | course_id | INDEX | 加速课程选课记录查询 |
| grades | student_id | INDEX | 加速学生成绩查询 |
| grades | course_id | INDEX | 加速课程成绩查询 |

### 6.2 索引设计原则

1. **主键索引**：数据库自动为主键创建唯一索引
2. **外键索引**：为外键字段创建索引，加速关联查询
3. **查询字段索引**：为常用查询条件字段创建索引
4. **复合索引**：对于多条件查询，考虑创建复合索引

---

## 七、数据库操作流程

### 7.1 选课流程

```
1. 学生选择课程
   ↓
2. 检查学生是否存在
   ↓
3. 检查课程是否存在
   ↓
4. 检查是否已选该课程（UNIQUE约束）
   ↓
5. 检查课程容量（SELECT COUNT + capacity比较）
   ↓
6. 检查时间冲突（查询已选课程时间）
   ↓
7. 插入选课记录
```

### 7.2 成绩录入流程

```
1. 选择学生和课程
   ↓
2. 输入分数（0-100）
   ↓
3. 自动计算等级（A/B/C/D/F）
   ↓
4. 插入/更新成绩记录（INSERT OR REPLACE）
```

---

## 八、数据规模

| 表名 | 预计记录数 | 说明 |
| :--- | :--- | :--- |
| students | 100-200 | 学生表 |
| teachers | 10-20 | 教师表 |
| courses | 10-20 | 课程表 |
| enrollments | 300-600 | 选课记录表（平均每人3门课） |
| grades | 200-400 | 成绩表（部分课程有成绩） |

---

## 九、总结

本数据库设计遵循以下原则：

1. **规范化**：达到BCNF级别，消除冗余和更新异常
2. **完整性**：通过约束保证数据完整性
3. **性能**：通过索引优化查询性能
4. **扩展性**：表结构设计合理，便于后续扩展功能

---

**文档版本**：v1.0  
**创建日期**：2024年  
**作者**：Trae