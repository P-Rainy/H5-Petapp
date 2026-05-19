"""
伴宠小程序 - 数据库连接模块
提供MySQL数据库连接和基本操作
"""

import pymysql
from pymysql.cursors import DictCursor
from contextlib import contextmanager
import config

class Database:
    """数据库连接管理类"""
    
    def __init__(self):
        self.config = config.DB_CONFIG.copy()
        self.config['cursorclass'] = DictCursor
    
    def get_connection(self):
        """获取数据库连接"""
        return pymysql.connect(**self.config)
    
    @contextmanager
    def get_cursor(self):
        """上下文管理器，自动管理连接和游标"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
    
    def execute(self, sql, params=None):
        """执行SQL语句"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.lastrowid
    
    def query_one(self, sql, params=None):
        """查询单条数据"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchone()
    
    def query_all(self, sql, params=None):
        """查询多条数据"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params)
            return cursor.fetchall()
    
    def exists(self, sql, params=None):
        """检查数据是否存在"""
        result = self.query_one(sql, params)
        return result is not None

# 全局数据库实例
db = Database()
