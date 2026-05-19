"""
伴宠小程序 - Flask后端核心配置
Python 3.8 兼容版本
支持JWT身份鉴权、MySQL 8.0数据库
"""

import os
from datetime import timedelta

# 数据库配置
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 3306)),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'Py180130206119@'),
    'database': os.getenv('DB_NAME', 'pet_companion'),
    'charset': 'utf8mb4',
    'cursorclass': None  # 将在db.py中设置为DictCursor
}

# JWT配置
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'pet-companion-secret-key-2024')
JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=7)  # Token有效期7天

# 服务器配置
SERVER_HOST = os.getenv('SERVER_HOST', '0.0.0.0')
SERVER_PORT = int(os.getenv('SERVER_PORT', 5000))
DEBUG_MODE = os.getenv('DEBUG', 'True').lower() == 'true'

# 分页配置
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# 奖励配置
REWARD_CONFIG = {
    'daily_checkin': 10,  # 每日签到奖励贝壳
    'walk_per_meter': 0.1,  # 散步每米奖励
    'questionnaire': 20,  # 问答奖励
    'task_reward_min': 10,  # 任务奖励最小值
    'task_reward_max': 50  # 任务奖励最大值
}

# 宠物属性配置
PET_CONFIG = {
    'max_mood': 100,
    'max_intimacy': 100,
    'max_health': 100,
    'max_hunger': 100,
    'max_cleanliness': 100,
    'behavior_cooldown': 60,  # 行为冷却时间（秒）
    'auto_behavior_interval': 300  # 自动行为触发间隔（秒）
}

# 散步场景配置
WALK_SCENES = {
    'park': {'name': '公园', 'shell_rate': 1.0},
    'beach': {'name': '海边', 'shell_rate': 1.5},
    'forest': {'name': '森林', 'shell_rate': 1.2},
    'mountain': {'name': '山顶', 'shell_rate': 2.0}
}
