#!/usr/bin/env python3
"""初始化本地数据库（模拟 RDS MySQL 的初始化 SQL）

对应官方附录的 SQL：
    create database test;
    use test;
    create table RdsKillsTest(id varchar(255), value varchar(255));
"""
import os
import sqlite3
import sys

db = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "test.db")
os.makedirs(os.path.dirname(db) or ".", exist_ok=True)
con = sqlite3.connect(db)
con.execute("CREATE TABLE IF NOT EXISTS RdsKillsTest(id varchar(255), value varchar(255))")
con.commit()
con.close()
print(f"数据库已初始化：{db}（表 RdsKillsTest）")
