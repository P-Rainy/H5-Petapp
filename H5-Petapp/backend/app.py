"""
伴宠小程序 - Flask API主应用
支持7大关卡全部功能
包含宠物管理、装扮、互动、双人系统、心情日记、散步、纪念日等功能
"""

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, date
import json
import random
import string
import config
import db

# 创建Flask应用
app = Flask(__name__)
app.config['SECRET_KEY'] = config.JWT_SECRET_KEY
app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config.JWT_ACCESS_TOKEN_EXPIRES

# 启用CORS
CORS(app, resources={r"/api/*": {"origins": "*"}})

# 初始化JWT
jwt = JWTManager(app)

# ==========================================
# 辅助函数
# ==========================================

def success_response(data=None, message="操作成功"):
    """成功响应格式"""
    response = {'code': 200, 'message': message}
    if data is not None:
        response['data'] = data
    return jsonify(response)

def error_response(message, code=400):
    """错误响应格式"""
    return jsonify({'code': code, 'message': message}), code

def get_current_user_id():
    """获取当前登录用户ID"""
    try:
        return get_jwt_identity()
    except:
        return None

# ==========================================
# 认证相关API
# ==========================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    nickname = data.get('nickname')
    
    if not username or not password:
        return error_response("用户名和密码不能为空")
    
    if db.db.exists("SELECT id FROM users WHERE username = %s", (username,)):
        return error_response("用户名已存在")
    
    password_hash = generate_password_hash(password)
    user_id = db.db.execute(
        "INSERT INTO users (username, password, nickname) VALUES (%s, %s, %s)",
        (username, password_hash, nickname or username)
    )
    
    db.db.execute(
        "INSERT INTO user_assets (user_id, shell_coin, last_login_date) VALUES (%s, 100, CURDATE())",
        (user_id,)
    )
    
    return success_response({'user_id': user_id}, "注册成功")

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if not username or not password:
        return error_response("用户名和密码不能为空")
    
    user = db.db.query_one(
        "SELECT id, username, password FROM users WHERE username = %s",
        (username,)
    )
    
    if not user or not check_password_hash(user['password'], password):
        return error_response("用户名或密码错误")
    
    from flask_jwt_extended import create_access_token
    token = create_access_token(identity=user['id'])
    
    db.db.execute(
        "UPDATE user_assets SET last_login_date = CURDATE(), total_login_days = total_login_days + 1 WHERE user_id = %s",
        (user['id'],)
    )
    
    user_info = db.db.query_one(
        "SELECT id, username, nickname, avatar, gender FROM users WHERE id = %s",
        (user['id'],)
    )
    
    return success_response({
        'token': token,
        'user': user_info
    }, "登录成功")

@app.route('/api/auth/userinfo', methods=['GET'])
@jwt_required()
def get_user_info():
    """获取当前用户信息"""
    user_id = get_current_user_id()
    user = db.db.query_one(
        "SELECT id, username, nickname, avatar, gender, phone, created_at FROM users WHERE id = %s",
        (user_id,)
    )
    if not user:
        return error_response("用户不存在", 404)
    return success_response(user)

# ==========================================
# 宠物相关API
# ==========================================

@app.route('/api/pet/create', methods=['POST'])
@jwt_required()
def create_pet():
    """创建宠物"""
    user_id = get_current_user_id()
    data = request.get_json()
    
    pet_id = db.db.execute(
        """INSERT INTO pets (user_id, pet_type, pet_name, gender, birthday, constellation, 
           appearance, accessories, background) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        (user_id, data.get('pet_type', 'cat'), data.get('pet_name'), data.get('gender'),
         data.get('birthday'), data.get('constellation'), json.dumps(data.get('appearance', {})),
         json.dumps(data.get('accessories', {})), data.get('background', 'default'))
    )
    
    # 初始化宠物小屋
    db.db.execute(
        "INSERT INTO pet_houses (pet_id, style) VALUES (%s, 'simple')",
        (pet_id,)
    )
    
    return success_response({'pet_id': pet_id}, "宠物创建成功")

@app.route('/api/pet/info', methods=['GET'])
@jwt_required()
def get_pet_info():
    """获取宠物信息"""
    user_id = get_current_user_id()
    pet = db.db.query_one(
        "SELECT * FROM pets WHERE user_id = %s ORDER BY created_at DESC LIMIT 1",
        (user_id,)
    )
    
    if not pet:
        return error_response("还未创建宠物", 404)
    
    if pet['appearance']:
        pet['appearance'] = json.loads(pet['appearance'])
    if pet['accessories']:
        pet['accessories'] = json.loads(pet['accessories'])
    
    return success_response(pet)

@app.route('/api/pet/update', methods=['PUT'])
@jwt_required()
def update_pet():
    """更新宠物信息"""
    user_id = get_current_user_id()
    data = request.get_json()
    
    pet = db.db.query_one("SELECT id FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    updates = []
    values = []
    
    if 'pet_name' in data:
        updates.append("pet_name = %s")
        values.append(data['pet_name'])
    if 'appearance' in data:
        updates.append("appearance = %s")
        values.append(json.dumps(data['appearance']))
    if 'accessories' in data:
        updates.append("accessories = %s")
        values.append(json.dumps(data['accessories']))
    if 'background' in data:
        updates.append("background = %s")
        values.append(data['background'])
    
    if updates:
        values.append(pet['id'])
        db.db.execute(
            f"UPDATE pets SET {', '.join(updates)} WHERE id = %s",
            values
        )
    
    return success_response(message="更新成功")

# ==========================================
# 关卡1：宠物小屋装扮
# ==========================================

@app.route('/api/house/info', methods=['GET'])
@jwt_required()
def get_house_info():
    """获取宠物小屋信息"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT id FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    house = db.db.query_one(
        "SELECT * FROM pet_houses WHERE pet_id = %s",
        (pet['id'],)
    )
    
    if house and house['furniture_layout']:
        house['furniture_layout'] = json.loads(house['furniture_layout'])
    
    return success_response(house)

@app.route('/api/house/style', methods=['PUT'])
@jwt_required()
def update_house_style():
    """更新小屋风格"""
    user_id = get_current_user_id()
    data = request.get_json()
    style = data.get('style', 'simple')
    
    pet = db.db.query_one("SELECT id FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    db.db.execute(
        "UPDATE pet_houses SET style = %s WHERE pet_id = %s",
        (style, pet['id'])
    )
    
    return success_response(message="风格更新成功")

@app.route('/api/house/furniture', methods=['PUT'])
@jwt_required()
def update_furniture_layout():
    """更新家具布局"""
    user_id = get_current_user_id()
    data = request.get_json()
    layout = data.get('layout', [])
    
    pet = db.db.query_one("SELECT id FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    db.db.execute(
        "UPDATE pet_houses SET furniture_layout = %s WHERE pet_id = %s",
        (json.dumps(layout), pet['id'])
    )
    
    return success_response(message="布局保存成功")

@app.route('/api/shop/furniture', methods=['GET'])
def get_furniture_shop():
    """获取家具商店"""
    style = request.args.get('style', 'all')
    
    if style == 'all':
        items = db.db.query_all("SELECT * FROM furniture_items ORDER BY category, price")
    else:
        items = db.db.query_all(
            "SELECT * FROM furniture_items WHERE style = %s OR style = 'simple' ORDER BY category, price",
            (style,)
        )
    
    return success_response(items)

@app.route('/api/shop/owned-furniture', methods=['GET'])
@jwt_required()
def get_owned_furniture():
    """获取用户已购买的家具"""
    user_id = get_current_user_id()
    
    items = db.db.query_all(
        "SELECT uf.furniture_id, fi.name, fi.icon, fi.price, fi.category "
        "FROM user_furniture uf "
        "JOIN furniture_items fi ON uf.furniture_id = fi.id "
        "WHERE uf.user_id = %s",
        (user_id,)
    )
    
    return success_response(items)

@app.route('/api/shop/buy', methods=['POST'])
@jwt_required()
def buy_furniture():
    """购买家具"""
    user_id = get_current_user_id()
    data = request.get_json()
    furniture_id = data.get('furniture_id')
    
    furniture = db.db.query_one("SELECT * FROM furniture_items WHERE id = %s", (furniture_id,))
    if not furniture:
        return error_response("家具不存在", 404)
    
    assets = db.db.query_one("SELECT shell_coin FROM user_assets WHERE user_id = %s", (user_id,))
    if assets['shell_coin'] < furniture['price']:
        return error_response("贝壳不足")
    
    # 检查是否已购买
    existing = db.db.query_one(
        "SELECT id FROM user_furniture WHERE user_id = %s AND furniture_id = %s",
        (user_id, furniture_id)
    )
    if existing:
        return error_response("您已经拥有这件家具了")
    
    # 扣减贝壳
    db.db.execute(
        "UPDATE user_assets SET shell_coin = shell_coin - %s WHERE user_id = %s",
        (furniture['price'], user_id)
    )
    
    # 记录购买记录
    db.db.execute(
        "INSERT INTO user_furniture (user_id, furniture_id, bought_at) VALUES (%s, %s, NOW())",
        (user_id, furniture_id)
    )
    
    return success_response({'shells_left': assets['shell_coin'] - furniture['price']}, "购买成功")

# ==========================================
# 关卡2：宠物日常活动
# ==========================================

@app.route('/api/pet/feed', methods=['POST'])
@jwt_required()
def feed_pet():
    """喂养宠物"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT * FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    hunger_change = random.randint(15, 25)
    intimacy_change = random.randint(5, 10)
    mood_change = random.randint(5, 8)
    
    new_hunger = min(100, pet['hunger'] + hunger_change)
    new_intimacy = min(100, pet['intimacy'] + intimacy_change)
    new_mood = min(100, pet['mood'] + mood_change)
    
    db.db.execute(
        "UPDATE pets SET hunger = %s, intimacy = %s, mood = %s WHERE id = %s",
        (new_hunger, new_intimacy, new_mood, pet['id'])
    )
    
    db.db.execute(
        "INSERT INTO pet_behaviors (pet_id, behavior_type, mood_change, intimacy_change) VALUES (%s, 'feed', %s, %s)",
        (pet['id'], mood_change, intimacy_change)
    )
    
    messages = [
        "宠物开心地吃完了食物！",
        "宠物吃得肚子圆滚滚的~",
        "宠物舔了舔嘴巴，很满足呢！",
        "好香的味道，宠物很喜欢！"
    ]
    
    return success_response({
        'hunger': new_hunger,
        'intimacy': new_intimacy,
        'mood': new_mood,
        'message': random.choice(messages)
    })

@app.route('/api/pet/bath', methods=['POST'])
@jwt_required()
def bath_pet():
    """给宠物洗澡"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT * FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    cleanliness_change = random.randint(20, 30)
    intimacy_change = random.randint(8, 12)
    mood_change = random.randint(10, 15)
    
    new_cleanliness = min(100, pet['cleanliness'] + cleanliness_change)
    new_intimacy = min(100, pet['intimacy'] + intimacy_change)
    new_mood = min(100, pet['mood'] + mood_change)
    
    db.db.execute(
        "UPDATE pets SET cleanliness = %s, intimacy = %s, mood = %s WHERE id = %s",
        (new_cleanliness, new_intimacy, new_mood, pet['id'])
    )
    
    db.db.execute(
        "INSERT INTO pet_behaviors (pet_id, behavior_type, mood_change, intimacy_change) VALUES (%s, 'bath', %s, %s)",
        (pet['id'], mood_change, intimacy_change)
    )
    
    messages = [
        "宠物洗完澡后毛发光亮顺滑！",
        "泡澡真舒服，宠物很享受~",
        "宠物抖了抖身体，水珠飞溅！",
        "干干净净的宠物更可爱了！"
    ]
    
    return success_response({
        'cleanliness': new_cleanliness,
        'intimacy': new_intimacy,
        'mood': new_mood,
        'message': random.choice(messages)
    })

@app.route('/api/pet/clean', methods=['POST'])
@jwt_required()
def clean_pet_waste():
    """清理宠物便便"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT * FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    intimacy_change = random.randint(3, 5)
    health_change = random.randint(5, 8)
    mood_change = random.randint(3, 5)
    
    new_intimacy = min(100, pet['intimacy'] + intimacy_change)
    new_health = min(100, pet['health'] + health_change)
    new_mood = min(100, pet['mood'] + mood_change)
    
    db.db.execute(
        "UPDATE pets SET intimacy = %s, health = %s, mood = %s WHERE id = %s",
        (new_intimacy, new_health, new_mood, pet['id'])
    )
    
    db.db.execute(
        "INSERT INTO pet_behaviors (pet_id, behavior_type, mood_change, intimacy_change, health_change) VALUES (%s, 'clean', %s, %s, %s)",
        (pet['id'], mood_change, intimacy_change, health_change)
    )
    
    return success_response({
        'intimacy': new_intimacy,
        'health': new_health,
        'mood': new_mood,
        'message': "环境清洁了，宠物很开心！"
    })

@app.route('/api/pet/play', methods=['POST'])
@jwt_required()
def play_with_pet():
    """和宠物玩耍"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT * FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    intimacy_change = random.randint(10, 15)
    mood_change = random.randint(15, 20)
    energy_cost = random.randint(5, 10)
    
    new_intimacy = min(100, pet['intimacy'] + intimacy_change)
    new_mood = min(100, pet['mood'] + mood_change)
    
    db.db.execute(
        "UPDATE pets SET intimacy = %s, mood = %s WHERE id = %s",
        (new_intimacy, new_mood, pet['id'])
    )
    
    db.db.execute(
        "INSERT INTO pet_behaviors (pet_id, behavior_type, mood_change, intimacy_change) VALUES (%s, 'play', %s, %s)",
        (pet['id'], mood_change, intimacy_change)
    )
    
    messages = [
        "宠物和你玩得很开心！",
        "跳跃、翻滚，宠物兴奋极了！",
        "一起玩耍的时光最快乐~",
        "宠物依偎在你身边撒娇！"
    ]
    
    return success_response({
        'intimacy': new_intimacy,
        'mood': new_mood,
        'message': random.choice(messages)
    })

@app.route('/api/pet/petting', methods=['POST'])
@jwt_required()
def pet_pet():
    """抚摸宠物"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT * FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    intimacy_change = random.randint(2, 5)
    mood_change = random.randint(3, 7)
    
    new_intimacy = min(100, pet['intimacy'] + intimacy_change)
    new_mood = min(100, pet['mood'] + mood_change)
    
    db.db.execute(
        "UPDATE pets SET intimacy = %s, mood = %s WHERE id = %s",
        (new_intimacy, new_mood, pet['id'])
    )
    
    db.db.execute(
        "INSERT INTO pet_behaviors (pet_id, behavior_type, mood_change, intimacy_change) VALUES (%s, 'pet', %s, %s)",
        (pet['id'], mood_change, intimacy_change)
    )
    
    messages = [
        "宠物发出满足的呼噜声~",
        "轻轻抚摸，宠物眯起了眼睛",
        "你的手好温暖，宠物很享受",
        "宠物蹭了蹭你的手心",
        "被爱的感觉真好，宠物很幸福"
    ]
    
    return success_response({
        'intimacy': new_intimacy,
        'mood': new_mood,
        'message': random.choice(messages)
    })

@app.route('/api/pet/status', methods=['GET'])
@jwt_required()
def get_pet_status():
    """获取宠物状态"""
    user_id = get_current_user_id()
    pet = db.db.query_one("SELECT mood, intimacy, health, hunger, cleanliness FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    return success_response(pet)

# ==========================================
# 关卡3：双人核心互动
# ==========================================

@app.route('/api/partner/bind', methods=['POST'])
@jwt_required()
def bind_partner():
    """绑定伴侣"""
    user_id = get_current_user_id()
    data = request.get_json()
    partner_username = data.get('partner_username')
    
    partner = db.db.query_one("SELECT id FROM users WHERE username = %s", (partner_username,))
    if not partner:
        return error_response("用户不存在")
    
    if partner['id'] == user_id:
        return error_response("不能绑定自己")
    
    existing = db.db.query_one(
        "SELECT id FROM partner_bindings WHERE user_id = %s AND partner_id = %s",
        (user_id, partner['id'])
    )
    if existing:
        return error_response("已经绑定过此用户")
    
    db.db.execute(
        "INSERT INTO partner_bindings (user_id, partner_id, status) VALUES (%s, %s, 'active')",
        (user_id, partner['id'])
    )
    db.db.execute(
        "INSERT INTO partner_bindings (user_id, partner_id, status) VALUES (%s, %s, 'active')",
        (partner['id'], user_id)
    )
    
    binding_id = db.db.query_one(
        "SELECT id FROM partner_bindings WHERE user_id = %s AND partner_id = %s",
        (user_id, partner['id'])
    )['id']
    
    default_tasks = [
        ("今天一起和宠物玩耍", random.randint(10, 30)),
        ("给对方发送一条暖心消息", random.randint(5, 15)),
        ("一起完成一次宠物喂食", random.randint(10, 25)),
        ("共同装饰宠物小屋", random.randint(15, 35))
    ]
    
    for task_name, reward in default_tasks:
        db.db.execute(
            "INSERT INTO couple_tasks (binding_id, task_name, reward_shells) VALUES (%s, %s, %s)",
            (binding_id, task_name, reward)
        )
    
    return success_response(message="绑定成功")

@app.route('/api/partner/info', methods=['GET'])
@jwt_required()
def get_partner_info():
    """获取伴侣信息"""
    user_id = get_current_user_id()
    
    binding = db.db.query_one(
        "SELECT partner_id FROM partner_bindings WHERE user_id = %s AND status = 'active'",
        (user_id,)
    )
    
    if not binding:
        return success_response(None)
    
    partner = db.db.query_one(
        "SELECT id, username, nickname, avatar, gender FROM users WHERE id = %s",
        (binding['partner_id'],)
    )
    
    return success_response(partner)

@app.route('/api/partner/questions', methods=['GET'])
@jwt_required()
def get_couple_questions():
    """获取双人问答列表"""
    user_id = get_current_user_id()
    
    questions = db.db.query_all(
        """SELECT q.*, u.username as asker_name 
           FROM couple_questions q 
           JOIN users u ON q.user_id = u.id 
           WHERE q.user_id IN (SELECT partner_id FROM partner_bindings WHERE user_id = %s) 
           OR q.user_id = %s
           ORDER BY q.created_at DESC""",
        (user_id, user_id)
    )
    
    return success_response(questions)

@app.route('/api/partner/question', methods=['POST'])
@jwt_required()
def add_question():
    """添加问答"""
    user_id = get_current_user_id()
    data = request.get_json()
    question = data.get('question')
    
    if not question:
        return error_response("问题内容不能为空")
    
    q_id = db.db.execute(
        "INSERT INTO couple_questions (user_id, question) VALUES (%s, %s)",
        (user_id, question)
    )
    
    return success_response({'question_id': q_id}, "问题已提交")

@app.route('/api/partner/answer', methods=['POST'])
@jwt_required()
def answer_question():
    """回答问答"""
    user_id = get_current_user_id()
    data = request.get_json()
    question_id = data.get('question_id')
    answer = data.get('answer')
    
    if not answer:
        return error_response("回答内容不能为空")
    
    question = db.db.query_one("SELECT * FROM couple_questions WHERE id = %s", (question_id,))
    if not question:
        return error_response("问题不存在", 404)
    
    db.db.execute(
        "UPDATE couple_questions SET partner_answer = %s, status = 'both_answered', answered_at = NOW() WHERE id = %s",
        (answer, question_id)
    )
    
    reward = config.REWARD_CONFIG['questionnaire']
    db.db.execute(
        "UPDATE user_assets SET shell_coin = shell_coin + %s WHERE user_id = %s",
        (reward, user_id)
    )
    
    return success_response({'reward': reward}, "回答成功，获得奖励！")

@app.route('/api/partner/tasks', methods=['GET'])
@jwt_required()
def get_couple_tasks():
    """获取双人任务列表"""
    user_id = get_current_user_id()
    
    tasks = db.db.query_all(
        """SELECT t.* FROM couple_tasks t
           JOIN partner_bindings pb ON t.binding_id = pb.id
           WHERE pb.user_id = %s AND pb.status = 'active'""",
        (user_id,)
    )
    
    return success_response(tasks)

@app.route('/api/partner/task/complete', methods=['POST'])
@jwt_required()
def complete_task():
    """完成任务"""
    user_id = get_current_user_id()
    data = request.get_json()
    task_id = data.get('task_id')
    
    task = db.db.query_one(
        """SELECT t.* FROM couple_tasks t
           JOIN partner_bindings pb ON t.binding_id = pb.id
           WHERE t.id = %s AND pb.user_id = %s AND pb.status = 'active'""",
        (task_id, user_id)
    )
    
    if not task:
        return error_response("任务不存在", 404)
    
    if task['status'] == 'completed':
        return error_response("任务已完成")
    
    db.db.execute(
        "UPDATE couple_tasks SET status = 'completed', completed_at = NOW() WHERE id = %s",
        (task_id,)
    )
    
    db.db.execute(
        "UPDATE user_assets SET shell_coin = shell_coin + %s WHERE user_id = %s",
        (task['reward_shells'], user_id)
    )
    
    return success_response({'reward': task['reward_shells']}, "任务完成！")

# ==========================================
# 关卡4：休闲小游戏
# ==========================================

@app.route('/api/game/rewards/claim', methods=['POST'])
@jwt_required()
def claim_game_reward():
    """领取游戏奖励"""
    user_id = get_current_user_id()
    data = request.get_json()
    reward_type = data.get('type')
    
    rewards = {
        'daily': random.randint(10, 20),
        'meal': random.randint(5, 15),
        'dressup': random.randint(8, 18)
    }
    
    reward = rewards.get(reward_type, 10)
    
    db.db.execute(
        "UPDATE user_assets SET shell_coin = shell_coin + %s WHERE user_id = %s",
        (reward, user_id)
    )
    
    db.db.execute(
        "INSERT INTO game_rewards (user_id, reward_type, source, quantity) VALUES (%s, 'shell', %s, %s)",
        (user_id, reward_type, reward)
    )
    
    return success_response({'reward': reward, 'total_shells': reward}, "奖励已领取！")

# ==========================================
# 关卡5：心情日记
# ==========================================

@app.route('/api/diary/list', methods=['GET'])
@jwt_required()
def get_diary_list():
    """获取日记列表"""
    user_id = get_current_user_id()
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', config.DEFAULT_PAGE_SIZE))
    offset = (page - 1) * page_size
    
    diaries = db.db.query_all(
        """SELECT d.*, u.username, u.nickname, u.avatar,
           (SELECT COUNT(*) FROM diary_comments WHERE diary_id = d.id) as comment_count
           FROM mood_diaries d
           JOIN users u ON d.user_id = u.id
           WHERE d.user_id = %s OR d.user_id IN (SELECT partner_id FROM partner_bindings WHERE user_id = %s AND status = 'active')
           ORDER BY d.created_at DESC
           LIMIT %s OFFSET %s""",
        (user_id, user_id, page_size, offset)
    )
    
    return success_response(diaries)

@app.route('/api/diary/add', methods=['POST'])
@jwt_required()
def add_diary():
    """发布日记"""
    user_id = get_current_user_id()
    data = request.get_json()
    
    diary_id = db.db.execute(
        """INSERT INTO mood_diaries (user_id, content, mood_tag, location_lat, location_lng, location_name) 
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (user_id, data.get('content'), data.get('mood_tag'),
         data.get('lat'), data.get('lng'), data.get('location_name'))
    )
    
    return success_response({'diary_id': diary_id}, "发布成功")

@app.route('/api/diary/comment', methods=['POST'])
@jwt_required()
def add_comment():
    """评论日记"""
    user_id = get_current_user_id()
    data = request.get_json()
    
    comment_id = db.db.execute(
        "INSERT INTO diary_comments (diary_id, user_id, content) VALUES (%s, %s, %s)",
        (data.get('diary_id'), user_id, data.get('content'))
    )
    
    return success_response({'comment_id': comment_id}, "评论成功")

@app.route('/api/diary/<int:diary_id>/comments', methods=['GET'])
@jwt_required()
def get_diary_comments(diary_id):
    """获取日记评论"""
    comments = db.db.query_all(
        """SELECT c.*, u.username, u.nickname, u.avatar
           FROM diary_comments c
           JOIN users u ON c.user_id = u.id
           WHERE c.diary_id = %s
           ORDER BY c.created_at ASC""",
        (diary_id,)
    )
    
    return success_response(comments)

@app.route('/api/distance/calculate', methods=['GET'])
@jwt_required()
def calculate_distance():
    """计算与伴侣的距离"""
    user_id = get_current_user_id()
    
    partner = db.db.query_one(
        """SELECT u.id, u.latitude, u.longitude 
           FROM users u
           JOIN partner_bindings pb ON u.id = pb.partner_id
           WHERE pb.user_id = %s AND pb.status = 'active'""",
        (user_id,)
    )
    
    if not partner or not partner.get('latitude') or not partner.get('longitude'):
        return success_response({'distance': None, 'message': '伴侣未开启定位'})
    
    user_lat = request.args.get('lat', type=float)
    user_lng = request.args.get('lng', type=float)
    
    if not user_lat or not user_lng:
        return error_response("缺少位置信息")
    
    distance = calculate_haversine_distance(user_lat, user_lng, partner['latitude'], partner['longitude'])
    
    return success_response({'distance': round(distance, 2)})

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """计算两点间的球面距离（公里）"""
    from math import radians, cos, sin, asin, sqrt
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    r = 6371  # 地球半径（公里）
    
    return c * r

# ==========================================
# 关卡6：户外散步
# ==========================================

@app.route('/api/walk/start', methods=['POST'])
@jwt_required()
def start_walk():
    """开始散步"""
    user_id = get_current_user_id()
    data = request.get_json()
    scene = data.get('scene', 'park')
    
    pet = db.db.query_one("SELECT * FROM pets WHERE user_id = %s", (user_id,))
    if not pet:
        return error_response("宠物不存在", 404)
    
    events = []
    shells_earned = 0
    distance = random.randint(500, 2000)
    
    event_chance = random.random()
    if event_chance < 0.3:
        shells = random.randint(5, 15)
        shells_earned += shells
        events.append({'type': 'shell', 'count': shells})
        db.db.execute(
            "UPDATE user_assets SET shell_coin = shell_coin + %s WHERE user_id = %s",
            (shells, user_id)
        )
    elif event_chance < 0.5:
        events.append({'type': 'gift', 'name': '小礼物'})
    elif event_chance < 0.7:
        events.append({'type': 'animal', 'name': '偶遇小动物'})
    
    mood_increase = random.randint(10, 20)
    new_mood = min(100, pet['mood'] + mood_increase)
    
    db.db.execute(
        "UPDATE pets SET mood = %s WHERE id = %s",
        (new_mood, pet['id'])
    )
    
    walk_id = db.db.execute(
        """INSERT INTO walk_records (pet_id, scene, distance, shells_earned, events_triggered, duration)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (pet['id'], scene, distance, shells_earned, json.dumps(events), random.randint(300, 1800))
    )
    
    return success_response({
        'walk_id': walk_id,
        'distance': distance,
        'shells_earned': shells_earned,
        'events': events,
        'mood': new_mood
    }, "散步完成！")

@app.route('/api/walk/scenes', methods=['GET'])
def get_walk_scenes():
    """获取散步场景列表"""
    return success_response(config.WALK_SCENES)

# ==========================================
# 关卡7：纪念日和经期记录
# ==========================================

@app.route('/api/anniversary/list', methods=['GET'])
@jwt_required()
def get_anniversaries():
    """获取纪念日列表"""
    user_id = get_current_user_id()
    
    anniversaries = db.db.query_all(
        "SELECT * FROM anniversaries WHERE user_id = %s ORDER BY date ASC",
        (user_id,)
    )
    
    result = []
    for ann in anniversaries:
        ann_dict = dict(ann)
        ann_dict['days_until'] = (ann['date'] - date.today()).days
        ann_dict['is_past'] = ann['date'] < date.today()
        result.append(ann_dict)
    
    return success_response(result)

@app.route('/api/anniversary/add', methods=['POST'])
@jwt_required()
def add_anniversary():
    """添加纪念日"""
    user_id = get_current_user_id()
    data = request.get_json()
    
    ann_id = db.db.execute(
        """INSERT INTO anniversaries (user_id, title, date, type, is_love_start, reminder_days)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (user_id, data.get('title'), data.get('date'), data.get('type', 'custom'),
         data.get('is_love_start', 0), data.get('reminder_days', 7))
    )
    
    if data.get('is_love_start'):
        db.db.execute(
            "UPDATE users SET love_start_date = %s WHERE id = %s",
            (data.get('date'), user_id)
        )
    
    return success_response({'anniversary_id': ann_id}, "添加成功")

@app.route('/api/anniversary/delete', methods=['DELETE'])
@jwt_required()
def delete_anniversary():
    """删除纪念日"""
    user_id = get_current_user_id()
    ann_id = request.args.get('id', type=int)
    
    db.db.execute(
        "DELETE FROM anniversaries WHERE id = %s AND user_id = %s",
        (ann_id, user_id)
    )
    
    return success_response(message="删除成功")

@app.route('/api/period/records', methods=['GET'])
@jwt_required()
def get_period_records():
    """获取经期记录"""
    user_id = get_current_user_id()
    
    records = db.db.query_all(
        "SELECT * FROM period_records WHERE user_id = %s ORDER BY start_date DESC",
        (user_id,)
    )
    
    return success_response(records)

@app.route('/api/period/add', methods=['POST'])
@jwt_required()
def add_period_record():
    """记录经期"""
    user_id = get_current_user_id()
    data = request.get_json()
    
    record_id = db.db.execute(
        """INSERT INTO period_records (user_id, start_date, end_date, cycle_length, period_length)
           VALUES (%s, %s, %s, %s, %s)""",
        (user_id, data.get('start_date'), data.get('end_date'),
         data.get('cycle_length', 28), data.get('period_length', 5))
    )
    
    return success_response({'record_id': record_id}, "记录成功")

@app.route('/api/period/predict', methods=['GET'])
@jwt_required()
def predict_period():
    """预测下次经期"""
    user_id = get_current_user_id()
    
    last_record = db.db.query_one(
        "SELECT * FROM period_records WHERE user_id = %s ORDER BY start_date DESC LIMIT 1",
        (user_id,)
    )
    
    if not last_record:
        return success_response({'next_period': None, 'message': '暂无数据'})
    
    next_date = last_record['start_date'] + timedelta(days=last_record['cycle_length'])
    days_until = (next_date - date.today()).days
    
    return success_response({
        'next_period_date': next_date.isoformat(),
        'days_until': days_until,
        'cycle_length': last_record['cycle_length']
    })

@app.route('/api/countdown/list', methods=['GET'])
@jwt_required()
def get_countdowns():
    """获取所有倒计时"""
    user_id = get_current_user_id()
    
    anniversaries = db.db.query_all(
        """SELECT title, date, 'anniversary' as type FROM anniversaries 
           WHERE user_id = %s AND date >= CURDATE()
           UNION
           SELECT title, date, 'period' as type FROM (
             SELECT DATE_ADD(start_date, INTERVAL cycle_length DAY) as date, '下次经期' as title
             FROM period_records WHERE user_id = %s ORDER BY start_date DESC LIMIT 1
           ) as period_dates""",
        (user_id, user_id)
    )
    
    result = []
    for item in anniversaries:
        item_dict = dict(item)
        item_dict['days_until'] = (item['date'] - date.today()).days
        result.append(item_dict)
    
    result.sort(key=lambda x: x['days_until'])
    
    return success_response(result)

# ==========================================
# 签到和资产相关
# ==========================================

@app.route('/api/checkin', methods=['POST'])
@jwt_required()
def daily_checkin():
    """每日签到"""
    user_id = get_current_user_id()
    today = date.today()
    
    existing = db.db.query_one(
        "SELECT id FROM daily_checkins WHERE user_id = %s AND checkin_date = %s",
        (user_id, today)
    )
    
    if existing:
        return error_response("今日已签到")
    
    reward = config.REWARD_CONFIG['daily_checkin']
    
    db.db.execute(
        "INSERT INTO daily_checkins (user_id, checkin_date, reward_shells) VALUES (%s, %s, %s)",
        (user_id, today, reward)
    )
    
    db.db.execute(
        "UPDATE user_assets SET shell_coin = shell_coin + %s WHERE user_id = %s",
        (reward, user_id)
    )
    
    return success_response({'reward': reward}, f"签到成功！获得{reward}贝壳")

@app.route('/api/assets', methods=['GET'])
@jwt_required()
def get_user_assets():
    """获取用户资产"""
    user_id = get_current_user_id()
    
    assets = db.db.query_one(
        "SELECT * FROM user_assets WHERE user_id = %s",
        (user_id,)
    )
    
    return success_response(assets)

# ==========================================
# 健康检查
# ==========================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    try:
        db.db.query_one("SELECT 1")
        return success_response({'status': 'healthy', 'database': 'connected'})
    except Exception as e:
        return error_response(f"Database error: {str(e)}", 500)

# ==========================================
# 启动应用
# ==========================================

# ==========================================
# 静态文件服务
# ==========================================

import os

@app.route('/')
def serve_index():
    """提供前端首页"""
    return app.send_static_file('../frontend/index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """提供前端静态文件"""
    # 检查是否是前端HTML文件
    if filename.endswith('.html'):
        frontend_path = os.path.join(os.path.dirname(__file__), '..', 'frontend', filename)
        if os.path.exists(frontend_path):
            return send_file(frontend_path)
    # 返回前端目录下的文件
    return send_from_directory('../frontend', filename)

@app.route('/index.html')
@app.route('/index')
def serve_index_html():
    """提供index.html"""
    return send_file('../frontend/index.html')

if __name__ == '__main__':
    print(f"伴宠小程序后端服务启动中...")
    print(f"服务器地址: http://{config.SERVER_HOST}:{config.SERVER_PORT}")
    print(f"前端页面: http://{config.SERVER_HOST}:{config.SERVER_PORT}/index.html")
    app.run(
        host=config.SERVER_HOST,
        port=config.SERVER_PORT,
        debug=config.DEBUG_MODE
    )
