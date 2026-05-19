"""
数据库初始化脚本
使用Python执行SQL文件
"""

import pymysql
import config

def init_database():
    try:
        # 连接MySQL
        conn = pymysql.connect(
            host=config.DB_CONFIG['host'],
            port=config.DB_CONFIG['port'],
            user=config.DB_CONFIG['user'],
            password=config.DB_CONFIG['password'],
            database=config.DB_CONFIG['database'],
            charset='utf8mb4'
        )
        
        cursor = conn.cursor()
        
        # 读取SQL文件
        with open('../database/init.sql', 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 按分号分割SQL语句
        sql_statements = sql_content.split(';')
        
        # 执行每个SQL语句
        for sql in sql_statements:
            sql = sql.strip()
            if sql and not sql.startswith('--'):
                try:
                    cursor.execute(sql)
                except Exception as e:
                    print(f"执行失败: {sql[:50]}...")
                    print(f"错误: {e}")
        
        conn.commit()
        print("数据库初始化成功！")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"数据库连接失败: {e}")

if __name__ == '__main__':
    init_database()
