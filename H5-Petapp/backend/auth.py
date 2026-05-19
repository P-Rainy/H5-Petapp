"""
伴宠小程序 - 用户认证模块
支持用户注册、登录、JWT Token管理
"""

from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import random
import string
import db
import config

class AuthService:
    """用户认证服务类"""
    
    @staticmethod
    def register(username, password, nickname=None):
        """
        用户注册
        :param username: 用户名
        :param password: 密码
        :param nickname: 昵称
        :return: (success, message, user_id)
        """
        # 检查用户名是否已存在
        if db.db.exists("SELECT id FROM users WHERE username = %s", (username,)):
            return False, "用户名已存在", None
        
        # 密码加密
        password_hash = generate_password_hash(password)
        
        # 创建用户
        user_id = db.db.execute(
            "INSERT INTO users (username, password, nickname) VALUES (%s, %s, %s)",
            (username, password_hash, nickname or username)
        )
        
        # 初始化用户资产
        db.db.execute(
            "INSERT INTO user_assets (user_id, shell_coin, last_login_date) VALUES (%s, 100, CURDATE())",
            (user_id,)
        )
        
        return True, "注册成功", user_id
    
    @staticmethod
    def login(username, password):
        """
        用户登录
        :param username: 用户名
        :param password: 密码
        :return: (success, message, token)
        """
        # 查询用户
        user = db.db.query_one(
            "SELECT id, username, password FROM users WHERE username = %s",
            (username,)
        )
        
        if not user:
            return False, "用户名或密码错误", None
        
        # 验证密码
        if not check_password_hash(user['password'], password):
            return False, "用户名或密码错误", None
        
        # 更新登录信息
        db.db.execute(
            "UPDATE user_assets SET last_login_date = CURDATE(), total_login_days = total_login_days + 1 WHERE user_id = %s",
            (user['id'],)
        )
        
        # 生成JWT Token
        token = create_access_token(identity=user['id'])
        
        return True, "登录成功", token
    
    @staticmethod
    def get_user_info(user_id):
        """
        获取用户信息
        :param user_id: 用户ID
        :return: 用户信息字典
        """
        user = db.db.query_one(
            "SELECT id, username, nickname, avatar, gender, phone, created_at FROM users WHERE id = %s",
            (user_id,)
        )
        return user
    
    @staticmethod
    def update_user_info(user_id, **kwargs):
        """
        更新用户信息
        :param user_id: 用户ID
        :param kwargs: 要更新的字段
        """
        allowed_fields = ['nickname', 'avatar', 'gender', 'phone']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields and v is not None}
        
        if not updates:
            return False, "没有需要更新的字段"
        
        set_clause = ', '.join([f"{k} = %s" for k in updates.keys()])
        values = list(updates.values()) + [user_id]
        
        db.db.execute(
            f"UPDATE users SET {set_clause} WHERE id = %s",
            values
        )
        
        return True, "更新成功"
    
    @staticmethod
    def generate_bind_code(user_id):
        """
        生成双人绑定码
        :param user_id: 用户ID
        :return: 绑定码
        """
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        
        # 存储绑定码
        db.db.execute(
            "INSERT INTO partner_bindings (user_id, partner_id, bind_code, status) VALUES (%s, %s, %s, 'pending')",
            (user_id, user_id, code)
        )
        
        return code
    
    @staticmethod
    def bind_partner(user_id, partner_id):
        """
        绑定伴侣
        :param user_id: 用户ID
        :param partner_id: 伴侣用户ID
        """
        # 检查是否已经绑定
        existing = db.db.query_one(
            "SELECT id FROM partner_bindings WHERE (user_id = %s AND partner_id = %s) OR (user_id = %s AND partner_id = %s)",
            (user_id, partner_id, partner_id, user_id)
        )
        
        if existing:
            return False, "已经绑定过此用户"
        
        # 创建双向绑定
        db.db.execute(
            "INSERT INTO partner_bindings (user_id, partner_id, status) VALUES (%s, %s, 'active')",
            (user_id, partner_id)
        )
        db.db.execute(
            "INSERT INTO partner_bindings (user_id, partner_id, status) VALUES (%s, %s, 'active')",
            (partner_id, user_id)
        )
        
        # 创建双人任务
        default_tasks = [
            "今天一起和宠物玩耍",
            "给对方发送一条暖心消息",
            "一起完成一次宠物喂食",
            "共同装饰宠物小屋"
        ]
        
        binding_id = db.db.query_one(
            "SELECT id FROM partner_bindings WHERE user_id = %s AND partner_id = %s",
            (user_id, partner_id)
        )['id']
        
        for task_name in default_tasks:
            db.db.execute(
                "INSERT INTO couple_tasks (binding_id, task_name, reward_shells) VALUES (%s, %s, %s)",
                (binding_id, task_name, random.randint(config.REWARD_CONFIG['task_reward_min'], config.REWARD_CONFIG['task_reward_max']))
            )
        
        return True, "绑定成功"

# 导出需要的装饰器
jwt_required_custom = jwt_required()
get_current_user_id = get_jwt_identity
