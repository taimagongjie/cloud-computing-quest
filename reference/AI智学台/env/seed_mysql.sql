-- ============================================================
--  SQL 练习库 lab —— 每次「重置环境」都会执行这个文件
--  库里有 5 张表：students / courses / enrollments / products / orders
-- ============================================================

DROP DATABASE IF EXISTS lab;
CREATE DATABASE lab DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE lab;
SET NAMES utf8mb4;

-- ---------- 学生表 ----------
CREATE TABLE students (
  id      INT PRIMARY KEY AUTO_INCREMENT COMMENT '学号',
  name    VARCHAR(20)  NOT NULL COMMENT '姓名',
  class   VARCHAR(20)  COMMENT '班级',
  city    VARCHAR(20)  COMMENT '城市',
  score   DECIMAL(5,1) COMMENT '入学成绩'
) COMMENT='学生表';

INSERT INTO students (name, class, city, score) VALUES
('张伟','高一1班','潍坊',88.5),
('李娜','高一1班','青岛',92.0),
('王强','高一2班','济南',76.5),
('刘洋','高一2班','潍坊',81.0),
('陈静','高一3班','烟台',95.5),
('赵磊','高一3班','青岛',68.0),
('孙悦','高一1班','济南',84.0),
('周鹏','高一2班','潍坊',73.5),
('吴倩','高一3班','烟台',89.0),
('郑浩','高一1班','青岛',77.0);

-- ---------- 课程表 ----------
CREATE TABLE courses (
  id      INT PRIMARY KEY AUTO_INCREMENT,
  title   VARCHAR(40) NOT NULL,
  teacher VARCHAR(20),
  credit  INT
) COMMENT='课程表';

INSERT INTO courses (title, teacher, credit) VALUES
('Linux基础','张老师',3),
('Docker容器','李老师',2),
('AWS云服务','王老师',4),
('SQL数据库','赵老师',3),
('Python编程','陈老师',2),
('网络原理','刘老师',3);

-- ---------- 选课成绩表 ----------
CREATE TABLE enrollments (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  student_id INT,
  course_id  INT,
  grade      DECIMAL(5,1),
  CONSTRAINT fk_enr_stu FOREIGN KEY (student_id) REFERENCES students(id),
  CONSTRAINT fk_enr_crs FOREIGN KEY (course_id)  REFERENCES courses(id)
) COMMENT='选课与成绩';

INSERT INTO enrollments (student_id, course_id, grade) VALUES
(1,1,85.0),(1,3,78.5),(1,4,90.0),
(2,1,95.0),(2,2,88.0),(2,4,92.5),
(3,1,60.0),(3,5,72.0),
(4,2,80.0),(4,3,74.5),(4,6,66.0),
(5,1,98.0),(5,3,91.0),(5,4,96.5),
(6,5,55.0),(6,6,58.5),
(7,2,83.0),(7,4,87.0),
(8,1,69.0),(8,6,71.0),
(9,3,89.5),(9,4,93.0),
(10,2,75.0),(10,5,64.0);

-- ---------- 产品表 ----------
CREATE TABLE products (
  id       INT PRIMARY KEY AUTO_INCREMENT,
  name     VARCHAR(40),
  category VARCHAR(20),
  price    DECIMAL(8,2),
  stock    INT
) COMMENT='云产品表';

INSERT INTO products (name, category, price, stock) VALUES
('云服务器ECS','计算',320.00,50),
('对象存储OSS','存储',45.00,200),
('云数据库RDS','数据库',480.00,30),
('负载均衡SLB','网络',120.00,80),
('弹性伸缩AS','计算',90.00,120),
('容器服务ACK','计算',260.00,40),
('云监控CMS','运维',60.00,150),
('虚拟私有云VPC','网络',0.00,999);

-- ---------- 订单表 ----------
CREATE TABLE orders (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  customer   VARCHAR(30),
  product_id INT,
  qty        INT,
  status     VARCHAR(20),
  order_date DATE
) COMMENT='订单表';

INSERT INTO orders (customer, product_id, qty, status, order_date) VALUES
('潍坊学院',1,2,'paid','2026-11-02'),
('青岛科技',3,1,'paid','2026-11-05'),
('济南数据',2,10,'paid','2026-11-08'),
('烟台网络',4,2,'pending','2026-11-11'),
('临沂电商',1,5,'paid','2026-11-15'),
('潍坊学院',6,1,'cancelled','2026-11-18'),
('青岛科技',5,3,'paid','2026-11-20'),
('济南数据',3,2,'pending','2026-11-25'),
('烟台网络',7,4,'paid','2026-12-01'),
('临沂电商',2,20,'paid','2026-12-03'),
('潍坊学院',4,1,'paid','2026-12-06'),
('青岛科技',1,3,'pending','2026-12-10'),
('济南数据',6,2,'paid','2026-12-14'),
('烟台网络',3,1,'cancelled','2026-12-18');

-- ---------- 常用视图：方便直接查 ----------
CREATE OR REPLACE VIEW v_order_detail AS
SELECT o.id AS 订单号, o.customer AS 客户, p.name AS 产品,
       o.qty AS 数量, p.price AS 单价, o.qty * p.price AS 金额,
       o.status AS 状态, o.order_date AS 下单日期
FROM orders o JOIN products p ON o.product_id = p.id;

SELECT '练习库 lab 已就绪' AS 结果;
