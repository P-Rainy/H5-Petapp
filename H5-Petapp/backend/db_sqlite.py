"""
伴宠小程序 - 数据库连接模块（SQLite版本）
提供SQLite数据库连接和基本操作，便于演示运行
"""

import sqlite3
import json
from contextlib import contextmanager

class Database:
    """数据库连接管理类"""
    
    def __init__(self, db_name='pet_companion.db'):
        self.db_name = db_name
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        with self.get_cursor() as cursor:
            # 用户表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    nickname TEXT,
                    avatar TEXT,
                    gender TEXT DEFAULT 'secret',
                    phone TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 宠物表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    pet_type TEXT DEFAULT 'cat',
                    pet_name TEXT NOT NULL,
                    gender TEXT DEFAULT 'secret',
                    birthday TEXT,
                    constellation TEXT,
                    appearance TEXT,
                    accessories TEXT,
                    background TEXT DEFAULT 'default',
                    mood INTEGER DEFAULT 100,
                    intimacy INTEGER DEFAULT 0,
                    health INTEGER DEFAULT 100,
                    hunger INTEGER DEFAULT 100,
                    cleanliness INTEGER DEFAULT 100,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 用户资产表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_assets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER UNIQUE NOT NULL,
                    shell_coin INTEGER DEFAULT 100,
                    total_login_days INTEGER DEFAULT 0,
                    last_login_date TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 每日签到表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS daily_checkins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    checkin_date TEXT NOT NULL,
                    reward_shells INTEGER DEFAULT 10,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 宠物小屋表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pet_houses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pet_id INTEGER UNIQUE NOT NULL,
                    style TEXT DEFAULT 'simple',
                    furniture_layout TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 家具商店表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS furniture_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    image TEXT,
                    style TEXT DEFAULT 'simple'
                )
            ''')
            
            # 双人绑定表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS partner_bindings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    partner_id INTEGER NOT NULL,
                    pet_id INTEGER,
                    bind_code TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 双人任务表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS couple_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    binding_id INTEGER NOT NULL,
                    task_name TEXT NOT NULL,
                    task_description TEXT,
                    reward_shells INTEGER DEFAULT 10,
                    status TEXT DEFAULT 'pending',
                    completed_at TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 双人问答表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS couple_questions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    question TEXT NOT NULL,
                    answer TEXT,
                    partner_answer TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    answered_at TEXT
                )
            ''')
            
            # 心情日记表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mood_diaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    mood_tag TEXT,
                    location_lat TEXT,
                    location_lng TEXT,
                    location_name TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 日记评论表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS diary_comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    diary_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 散步记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS walk_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pet_id INTEGER NOT NULL,
                    scene TEXT DEFAULT 'park',
                    distance INTEGER DEFAULT 0,
                    duration INTEGER DEFAULT 0,
                    shells_earned INTEGER DEFAULT 0,
                    events_triggered TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 纪念日表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS anniversaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    date TEXT NOT NULL,
                    type TEXT DEFAULT 'custom',
                    is_love_start INTEGER DEFAULT 0,
                    reminder_days INTEGER DEFAULT 7,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 经期记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS period_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT,
                    cycle_length INTEGER DEFAULT 28,
                    period_length INTEGER DEFAULT 5,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 游戏奖励表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS game_rewards (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    reward_type TEXT NOT NULL,
                    reward_id INTEGER,
                    source TEXT NOT NULL,
                    quantity INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 宠物行为记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pet_behaviors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pet_id INTEGER NOT NULL,
                    behavior_type TEXT NOT NULL,
                    behavior_time TEXT DEFAULT CURRENT_TIMESTAMP,
                    mood_change INTEGER DEFAULT 0,
                    intimacy_change INTEGER DEFAULT 0,
                    health_change INTEGER DEFAULT 0
                )
            ''')
            
            # 初始化家具数据
            cursor.execute('SELECT COUNT(*) FROM furniture_items')
            if cursor.fetchone()[0] == 0:
                furniture_data = [
                    ('简约床', 'bed', 50, 'simple'),
                    ('温馨床', 'bed', 80, 'cozy'),
                    ('度假躺椅', 'bed', 100, 'vacation'),
                    ('朋克沙发', 'bed', 120, 'punk'),
                    ('小木桌', 'table', 30, 'simple'),
                    ('圆茶几', 'table', 50, 'cozy'),
                    ('藤编桌', 'table', 70, 'vacation'),
                    ('金属桌', 'table', 90, 'punk'),
                    ('木椅', 'chair', 20, 'simple'),
                    ('布艺椅', 'chair', 40, 'cozy'),
                    ('吊椅', 'chair', 80, 'vacation'),
                    ('电竞椅', 'chair', 100, 'punk'),
                    ('盆栽', 'decoration', 15, 'simple'),
                    ('照片墙', 'decoration', 25, 'cozy'),
                    ('贝壳装饰', 'decoration', 35, 'vacation'),
                    ('霓虹灯', 'decoration', 60, 'punk'),
                    ('绿植', 'plant', 20, 'simple'),
                    ('花卉', 'plant', 30, 'cozy'),
                    ('仙人掌', 'plant', 25, 'vacation'),
                    ('多肉', 'plant', 15, 'punk'),
                    ('毛线球', 'toy', 10, 'simple'),
                    ('逗猫棒', 'toy', 15, 'cozy'),
                    ('飞盘', 'toy', 20, 'vacation'),
                    ('吉他', 'toy', 50, 'punk')
                ]
                cursor.executemany('INSERT INTO furniture_items (name, category, price, style) VALUES (?, ?, ?, ?)', furniture_data)
    
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_name)
    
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
    
    def _convert_params(self, params):
        """将MySQL风格的参数转换为SQLite风格"""
        if params is None:
            return []
        if isinstance(params, tuple):
            return list(params)
        return params
    
    def execute(self, sql, params=None):
        """执行SQL语句"""
        # 将 %s 替换为 ?
        sql = sql.replace('%s', '?')
        with self.get_cursor() as cursor:
            cursor.execute(sql, self._convert_params(params))
            return cursor.lastrowid
    
    def query_one(self, sql, params=None):
        """查询单条数据"""
        # 将 %s 替换为 ?
        sql = sql.replace('%s', '?')
        with self.get_cursor() as cursor:
            cursor.execute(sql, self._convert_params(params))
            result = cursor.fetchone()
            if result:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, result))
            return None
    
    def query_all(self, sql, params=None):
        """查询多条数据"""
        # 将 %s 替换为 ?
        sql = sql.replace('%s', '?')
        with self.get_cursor() as cursor:
            cursor.execute(sql, self._convert_params(params))
            results = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in results]
    
    def exists(self, sql, params=None):
        """检查数据是否存在"""
        result = self.query_one(sql, params)
        return result is not None

# 全局数据库实例
db = Database()
