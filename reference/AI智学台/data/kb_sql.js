/* SQL 命令知识库（MySQL 8.0 语法，练习库名 lab）
   字段：c=写法  d=作用  e=在练习库上的例子  lv=重要度(3必默写/2认得/1知道) */
(function () {
  window.KB.push({
    key: "sql", name: "SQL", color: "#e07c9c", groups: [

      { g: "库与表结构", items: [
        { c: "SHOW DATABASES;", d: "列出所有数据库", e: "SHOW DATABASES;", lv: 3 },
        { c: "USE lab;", d: "切换到指定数据库", e: "USE lab;", lv: 3 },
        { c: "SHOW TABLES;", d: "列出当前库里的所有表", e: "SHOW TABLES;", lv: 3 },
        { c: "DESC 表名;", d: "看表结构：字段名、类型、是否为空、默认值", e: "DESC students;", lv: 3 },
        { c: "SHOW CREATE TABLE 表名;", d: "看建表完整语句（含索引和约束）", e: "SHOW CREATE TABLE orders;", lv: 2 },
        { c: "CREATE DATABASE 库名;", d: "新建数据库", e: "CREATE DATABASE demo DEFAULT CHARACTER SET utf8mb4;", lv: 3 },
        { c: "DROP DATABASE 库名;", d: "删除数据库（连表带数据全没）", e: "DROP DATABASE demo;", lv: 2 },
        { c: "CREATE TABLE 表名 (字段 类型 约束);", d: "建表，最常用的一条 DDL", e: "CREATE TABLE t1 (id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(20) NOT NULL, age INT);", lv: 3 },
        { c: "ALTER TABLE 表 ADD 字段 类型;", d: "给表加字段", e: "ALTER TABLE students ADD phone VARCHAR(20);", lv: 2 },
        { c: "ALTER TABLE 表 MODIFY 字段 类型;", d: "改字段类型", e: "ALTER TABLE students MODIFY name VARCHAR(50);", lv: 1 },
        { c: "ALTER TABLE 表 DROP 字段;", d: "删字段", e: "ALTER TABLE students DROP phone;", lv: 1 },
        { c: "RENAME TABLE 旧 TO 新;", d: "改表名", e: "RENAME TABLE t1 TO t2;", lv: 1 },
        { c: "DROP TABLE 表名;", d: "删表（结构和数据都没）", e: "DROP TABLE t1;", lv: 2 },
        { c: "TRUNCATE TABLE 表名;", d: "清空表数据但保留表结构，比 DELETE 快", e: "TRUNCATE TABLE t1;", lv: 2 }
      ]},

      { g: "查询基础", items: [
        { c: "SELECT * FROM 表;", d: "查整张表全部数据", e: "SELECT * FROM students;", lv: 3 },
        { c: "SELECT 列1, 列2 FROM 表;", d: "只查需要的列（生产环境别用 *）", e: "SELECT name, city FROM students;", lv: 3 },
        { c: "WHERE 条件", d: "按条件筛选行", e: "SELECT * FROM students WHERE city = '潍坊';", lv: 3 },
        { c: "AND / OR", d: "多个条件同时成立 / 满足其一", e: "SELECT * FROM students WHERE city='潍坊' AND score > 80;", lv: 3 },
        { c: "IN (值1, 值2)", d: "等于其中任意一个", e: "SELECT * FROM students WHERE city IN ('潍坊','青岛');", lv: 3 },
        { c: "BETWEEN a AND b", d: "闭区间范围筛选", e: "SELECT * FROM students WHERE score BETWEEN 80 AND 90;", lv: 3 },
        { c: "LIKE '%关键词%'", d: "模糊匹配，% 代表任意多个字符", e: "SELECT * FROM students WHERE name LIKE '张%';", lv: 3 },
        { c: "LIKE '_x'", d: "下划线代表恰好一个字符", e: "SELECT * FROM products WHERE name LIKE '_云%';", lv: 2 },
        { c: "IS NULL / IS NOT NULL", d: "判断空值，不能用 = NULL", e: "SELECT * FROM students WHERE score IS NULL;", lv: 3 },
        { c: "DISTINCT", d: "去重，只留不重复的值", e: "SELECT DISTINCT city FROM students;", lv: 3 },
        { c: "AS 别名", d: "给列或表起个临时名字", e: "SELECT name AS 姓名, score AS 成绩 FROM students;", lv: 3 },
        { c: "NOT", d: "取反", e: "SELECT * FROM orders WHERE status <> 'paid';", lv: 2 },
        { c: "SELECT 1+1;", d: "不查表也能算表达式，用来验证连接", e: "SELECT 1+1 AS 结果;", lv: 1 }
      ]},

      { g: "排序与分页", items: [
        { c: "ORDER BY 列;", d: "升序排序（默认 ASC）", e: "SELECT * FROM students ORDER BY score;", lv: 3 },
        { c: "ORDER BY 列 DESC;", d: "降序排序", e: "SELECT * FROM students ORDER BY score DESC;", lv: 3 },
        { c: "ORDER BY 列1, 列2 DESC;", d: "多列排序，先按第一列，相同再按第二列", e: "SELECT * FROM students ORDER BY class, score DESC;", lv: 3 },
        { c: "LIMIT n;", d: "只取前 n 行", e: "SELECT * FROM students ORDER BY score DESC LIMIT 3;", lv: 3 },
        { c: "LIMIT 偏移, 条数;", d: "分页：从第几行开始取几条（从 0 数）", e: "SELECT * FROM students LIMIT 5, 5;", lv: 3 },
        { c: "ORDER BY ... LIMIT 1;", d: "取最大/最小的那一条", e: "SELECT * FROM students ORDER BY score DESC LIMIT 1;", lv: 2 }
      ]},

      { g: "聚合与分组", items: [
        { c: "COUNT(*)", d: "统计行数", e: "SELECT COUNT(*) FROM students;", lv: 3 },
        { c: "COUNT(列)", d: "统计该列非空值的个数", e: "SELECT COUNT(score) FROM students;", lv: 2 },
        { c: "COUNT(DISTINCT 列)", d: "统计去重后的个数", e: "SELECT COUNT(DISTINCT city) FROM students;", lv: 2 },
        { c: "SUM(列)", d: "求和", e: "SELECT SUM(qty) FROM orders;", lv: 3 },
        { c: "AVG(列)", d: "求平均值", e: "SELECT AVG(score) FROM students;", lv: 3 },
        { c: "MAX(列) / MIN(列)", d: "最大值 / 最小值", e: "SELECT MAX(score), MIN(score) FROM students;", lv: 3 },
        { c: "GROUP BY 列", d: "按列分组，统计时必用", e: "SELECT city, COUNT(*) FROM students GROUP BY city;", lv: 3 },
        { c: "GROUP BY + 聚合", d: "每组算一个值", e: "SELECT class, AVG(score) FROM students GROUP BY class;", lv: 3 },
        { c: "HAVING 条件", d: "对分组后的结果再筛选（不能用 WHERE）", e: "SELECT city, COUNT(*) AS n FROM students GROUP BY city HAVING n >= 2;", lv: 3 },
        { c: "WHERE 与 HAVING 区别", d: "WHERE 筛行在分组前，HAVING 筛组在分组后", e: "SELECT city, AVG(score) a FROM students WHERE score>70 GROUP BY city HAVING a>80;", lv: 3 },
        { c: "ROUND(x, 2)", d: "保留两位小数", e: "SELECT ROUND(AVG(score),2) FROM students;", lv: 2 }
      ]},

      { g: "多表查询", items: [
        { c: "JOIN ... ON", d: "内连接：只返回两边都有的行", e: "SELECT s.name, c.title FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id;", lv: 3 },
        { c: "LEFT JOIN ... ON", d: "左连接：左边全保留，右边没匹配就填 NULL", e: "SELECT s.name, e.grade FROM students s LEFT JOIN enrollments e ON s.id=e.student_id;", lv: 3 },
        { c: "RIGHT JOIN ... ON", d: "右连接：右边全保留", e: "SELECT s.name, e.grade FROM enrollments e RIGHT JOIN students s ON e.student_id=s.id;", lv: 2 },
        { c: "表别名", d: "给表起短名字，多表查询必用", e: "SELECT o.id, p.name FROM orders o JOIN products p ON o.product_id=p.id;", lv: 3 },
        { c: "子查询（标量）", d: "把一个查询结果当条件值用", e: "SELECT * FROM students WHERE score > (SELECT AVG(score) FROM students);", lv: 3 },
        { c: "子查询（IN）", d: "结果是一批值时用 IN", e: "SELECT * FROM students WHERE id IN (SELECT student_id FROM enrollments WHERE grade > 90);", lv: 3 },
        { c: "EXISTS", d: "判断子查询有没有返回行", e: "SELECT * FROM students s WHERE EXISTS (SELECT 1 FROM enrollments e WHERE e.student_id=s.id);", lv: 2 },
        { c: "UNION", d: "把两个查询结果上下拼起来（自动去重）", e: "SELECT city FROM students UNION SELECT city FROM students;", lv: 1 },
        { c: "三表联查", d: "成绩表同时连学生表和课程表", e: "SELECT s.name, c.title, e.grade FROM enrollments e JOIN students s ON e.student_id=s.id JOIN courses c ON e.course_id=c.id;", lv: 3 },
        { c: "视图 v_order_detail", d: "预先写好的多表查询，直接当表查", e: "SELECT * FROM v_order_detail WHERE 状态='paid';", lv: 2 }
      ]},

      { g: "增删改", items: [
        { c: "INSERT INTO 表 (列) VALUES (值);", d: "插入一行", e: "INSERT INTO students (name, class, city, score) VALUES ('测试','高一1班','潍坊',90.0);", lv: 3 },
        { c: "INSERT 多行", d: "一次插多行，逗号分隔", e: "INSERT INTO products (name,category,price,stock) VALUES ('A','计算',10,5),('B','存储',20,6);", lv: 3 },
        { c: "UPDATE 表 SET 列=值 WHERE 条件;", d: "改数据，不写 WHERE 会全表改掉", e: "UPDATE students SET score = 95 WHERE name = '张伟';", lv: 3 },
        { c: "UPDATE 改多列", d: "逗号分隔多个赋值", e: "UPDATE products SET price = price*0.9, stock = stock-1 WHERE id = 1;", lv: 3 },
        { c: "DELETE FROM 表 WHERE 条件;", d: "删行，不写 WHERE 会全表删光", e: "DELETE FROM students WHERE name = '测试';", lv: 3 },
        { c: "INSERT ... SELECT", d: "把查询结果直接插进另一张表", e: "INSERT INTO t1 (name) SELECT name FROM students WHERE city='潍坊';", lv: 1 },
        { c: "REPLACE INTO", d: "主键冲突就覆盖，不冲突就插入", e: "REPLACE INTO products (id,name,category,price,stock) VALUES (1,'云服务器ECS','计算',300,50);", lv: 1 },
        { c: "ON DUPLICATE KEY UPDATE", d: "插入冲突时改为更新", e: "INSERT INTO products (id,name,price) VALUES (1,'ECS',300) ON DUPLICATE KEY UPDATE price=300;", lv: 1 }
      ]},

      { g: "常用函数", items: [
        { c: "CONCAT(a, b)", d: "拼接字符串", e: "SELECT CONCAT(name, ' - ', city) FROM students;", lv: 3 },
        { c: "LENGTH(列)", d: "字符串长度", e: "SELECT name, LENGTH(name) FROM students;", lv: 2 },
        { c: "UPPER() / LOWER()", d: "转大小写", e: "SELECT UPPER(city) FROM students;", lv: 2 },
        { c: "SUBSTRING(列, 起始, 长度)", d: "截取子串", e: "SELECT SUBSTRING(name,1,1) FROM students;", lv: 2 },
        { c: "REPLACE(列, '旧', '新')", d: "替换字符串", e: "SELECT REPLACE(class,'高一','高二') FROM students;", lv: 2 },
        { c: "TRIM()", d: "去掉首尾空格", e: "SELECT TRIM(name) FROM students;", lv: 1 },
        { c: "IFNULL(a, b)", d: "a 为空就返回 b", e: "SELECT IFNULL(score, 0) FROM students;", lv: 2 },
        { c: "CASE WHEN ... THEN ... ELSE ... END", d: "条件分支，把数值翻译成文字", e: "SELECT name, CASE WHEN score>=90 THEN '优秀' WHEN score>=80 THEN '良好' ELSE '及格' END AS 等级 FROM students;", lv: 3 },
        { c: "NOW() / CURDATE()", d: "当前时间 / 当前日期", e: "SELECT NOW(), CURDATE();", lv: 3 },
        { c: "DATE_FORMAT(日期, '%Y-%m')", d: "格式化日期", e: "SELECT DATE_FORMAT(order_date,'%Y-%m') AS 月份, COUNT(*) FROM orders GROUP BY 月份;", lv: 3 },
        { c: "YEAR() / MONTH() / DAY()", d: "取日期里的年 / 月 / 日", e: "SELECT * FROM orders WHERE MONTH(order_date) = 12;", lv: 2 },
        { c: "DATEDIFF(a, b)", d: "两个日期相差多少天", e: "SELECT DATEDIFF(CURDATE(), order_date) FROM orders;", lv: 1 },
        { c: "ABS() / CEIL() / FLOOR()", d: "绝对值 / 向上取整 / 向下取整", e: "SELECT CEIL(AVG(score)) FROM students;", lv: 1 },
        { c: "GROUP_CONCAT(列)", d: "把一组值拼成一个字符串", e: "SELECT class, GROUP_CONCAT(name) FROM students GROUP BY class;", lv: 2 }
      ]},

      { g: "索引、约束与事务", items: [
        { c: "PRIMARY KEY", d: "主键：唯一且不为空，每张表一个", e: "id INT PRIMARY KEY AUTO_INCREMENT", lv: 3 },
        { c: "AUTO_INCREMENT", d: "自增，插入时不填自动编号", e: "id INT PRIMARY KEY AUTO_INCREMENT", lv: 3 },
        { c: "NOT NULL", d: "不允许为空", e: "name VARCHAR(20) NOT NULL", lv: 3 },
        { c: "UNIQUE", d: "唯一约束，值不能重复", e: "email VARCHAR(50) UNIQUE", lv: 2 },
        { c: "DEFAULT 值", d: "默认值", e: "status VARCHAR(20) DEFAULT 'pending'", lv: 2 },
        { c: "FOREIGN KEY (列) REFERENCES 表(列)", d: "外键：保证引用完整性", e: "FOREIGN KEY (student_id) REFERENCES students(id)", lv: 3 },
        { c: "CREATE INDEX 索引名 ON 表(列);", d: "建索引，加速查询", e: "CREATE INDEX idx_city ON students(city);", lv: 3 },
        { c: "SHOW INDEX FROM 表;", d: "看表上有哪些索引", e: "SHOW INDEX FROM students;", lv: 2 },
        { c: "DROP INDEX 索引名 ON 表;", d: "删索引", e: "DROP INDEX idx_city ON students;", lv: 1 },
        { c: "EXPLAIN SELECT ...;", d: "看执行计划，判断有没有走索引", e: "EXPLAIN SELECT * FROM students WHERE city='潍坊';", lv: 3 },
        { c: "BEGIN; / COMMIT; / ROLLBACK;", d: "事务：要么全成功要么全回滚", e: "BEGIN; UPDATE products SET stock=stock-1 WHERE id=1; COMMIT;", lv: 3 },
        { c: "SHOW PROCESSLIST;", d: "看当前有哪些连接在跑什么", e: "SHOW PROCESSLIST;", lv: 2 },
        { c: "SHOW VARIABLES LIKE '%max_connections%';", d: "查数据库配置参数", e: "SHOW VARIABLES LIKE '%max_connections%';", lv: 1 }
      ]},

      { g: "命令行与备份", items: [
        { c: "mysql -u用户 -p密码 -D 库", d: "命令行连数据库", e: "mysql -uroot -proot123 -D lab", lv: 3 },
        { c: "mysql ... -e \"SQL\"", d: "不进去，直接执行一条 SQL", e: "mysql -uroot -proot123 -D lab -e \"SELECT COUNT(*) FROM students;\"", lv: 3 },
        { c: "mysql ... -t", d: "用表格形式输出结果（默认是制表符分隔）", e: "mysql -uroot -proot123 -D lab -t -e \"SELECT * FROM courses;\"", lv: 2 },
        { c: "mysqldump -u用户 -p密码 库 > 文件.sql", d: "导出整库备份", e: "mysqldump -uroot -proot123 lab > lab.sql", lv: 3 },
        { c: "mysqldump ... --single-transaction", d: "不锁表导出（线上库必加）", e: "mysqldump -uroot -proot123 --single-transaction lab > lab.sql", lv: 2 },
        { c: "mysql ... < 文件.sql", d: "导入 SQL 文件", e: "mysql -uroot -proot123 -D lab < lab.sql", lv: 3 },
        { c: "mysql ... --table", d: "等价于 -t，表格输出", e: "mysql -uroot -proot123 -D lab --table", lv: 1 },
        { c: "SHOW GRANTS;", d: "看当前用户的权限", e: "SHOW GRANTS;", lv: 2 },
        { c: "CREATE USER 'u'@'%' IDENTIFIED BY 'p';", d: "建数据库用户", e: "CREATE USER 'app'@'%' IDENTIFIED BY 'Passw0rd';", lv: 2 },
        { c: "GRANT 权限 ON 库.表 TO 用户;", d: "授权", e: "GRANT SELECT, INSERT ON lab.* TO 'app'@'%';", lv: 2 },
        { c: "REVOKE 权限 ON 库.表 FROM 用户;", d: "收回权限", e: "REVOKE INSERT ON lab.* FROM 'app'@'%';", lv: 1 },
        { c: "FLUSH PRIVILEGES;", d: "让权限改动立即生效", e: "FLUSH PRIVILEGES;", lv: 2 }
      ]}
    ]
  });
})();
