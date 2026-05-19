/*
伴宠小程序 - API接口封装
统一处理前后端交互、Token管理、错误处理
*/

// API基础配置
const API_BASE_URL = 'http://192.168.172.168:5000/api';

// Token管理
const TokenManager = {
    // 获取Token
    get() {
        return localStorage.getItem('pet_token');
    },
    
    // 设置Token
    set(token) {
        localStorage.setItem('pet_token', token);
    },
    
    // 删除Token
    remove() {
        localStorage.removeItem('pet_token');
    },
    
    // 检查是否已登录
    isLoggedIn() {
        return !!this.get();
    }
};

// API请求封装
class ApiClient {
    constructor() {
        this.baseUrl = API_BASE_URL;
    }
    
    // 通用请求方法
    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const token = TokenManager.get();
        
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                if (response.status === 401) {
                    TokenManager.remove();
                    window.location.href = 'login.html';
                }
                throw new Error(data.message || '请求失败');
            }
            
            return data;
        } catch (error) {
            console.error('API请求错误:', error);
            throw error;
        }
    }
    
    // GET请求
    async get(endpoint, params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const url = queryString ? `${endpoint}?${queryString}` : endpoint;
        return this.request(url, { method: 'GET' });
    }
    
    // POST请求
    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    // PUT请求
    async put(endpoint, data) {
        return this.request(endpoint, {
            method: 'PUT',
            body: JSON.stringify(data)
        });
    }
    
    // DELETE请求
    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }
}

// 创建API客户端实例
const api = new ApiClient();

// 认证相关API
const AuthAPI = {
    // 注册
    async register(username, password, nickname) {
        return api.post('/auth/register', { username, password, nickname });
    },
    
    // 登录
    async login(username, password) {
        const result = await api.post('/auth/login', { username, password });
        if (result.data && result.data.token) {
            TokenManager.set(result.data.token);
            localStorage.setItem('pet_user', JSON.stringify(result.data.user));
        }
        return result;
    },
    
    // 获取用户信息
    async getUserInfo() {
        return api.get('/auth/userinfo');
    },
    
    // 登出
    logout() {
        TokenManager.remove();
        localStorage.removeItem('pet_user');
        window.location.href = 'login.html';
    },
    
    // 获取当前用户
    getCurrentUser() {
        const userStr = localStorage.getItem('pet_user');
        return userStr ? JSON.parse(userStr) : null;
    }
};

// 宠物相关API
const PetAPI = {
    // 创建宠物
    async create(petData) {
        return api.post('/pet/create', petData);
    },
    
    // 获取宠物信息
    async getInfo() {
        return api.get('/pet/info');
    },
    
    // 更新宠物
    async update(petData) {
        return api.put('/pet/update', petData);
    },
    
    // 喂养宠物
    async feed() {
        return api.post('/pet/feed');
    },
    
    // 给宠物洗澡
    async bath() {
        return api.post('/pet/bath');
    },
    
    // 清理便便
    async clean() {
        return api.post('/pet/clean');
    },
    
    // 和宠物玩耍
    async play() {
        return api.post('/pet/play');
    },
    
    // 抚摸宠物
    async petting() {
        return api.post('/pet/petting');
    },
    
    // 获取宠物状态
    async getStatus() {
        return api.get('/pet/status');
    }
};

// 小屋装扮API
const HouseAPI = {
    // 获取小屋信息
    async getInfo() {
        return api.get('/house/info');
    },
    
    // 更新小屋风格
    async updateStyle(style) {
        return api.put('/house/style', { style });
    },
    
    // 更新家具布局
    async updateFurniture(layout) {
        return api.put('/house/furniture', { layout });
    },
    
    // 获取家具商店
    async getFurnitureShop(style = 'all') {
        return api.get('/shop/furniture', { style });
    },
    
    // 购买家具
    async buyFurniture(furnitureId) {
        return api.post('/shop/buy', { furniture_id: furnitureId });
    }
};

// 双人互动API
const PartnerAPI = {
    // 绑定伴侣
    async bindPartner(partnerUsername) {
        return api.post('/partner/bind', { partner_username: partnerUsername });
    },
    
    // 获取伴侣信息
    async getPartnerInfo() {
        return api.get('/partner/info');
    },
    
    // 获取问答列表
    async getQuestions() {
        return api.get('/partner/questions');
    },
    
    // 添加问答
    async addQuestion(question) {
        return api.post('/partner/question', { question });
    },
    
    // 回答问答
    async answerQuestion(questionId, answer) {
        return api.post('/partner/answer', { question_id: questionId, answer });
    },
    
    // 获取双人任务
    async getTasks() {
        return api.get('/partner/tasks');
    },
    
    // 完成任务
    async completeTask(taskId) {
        return api.post('/partner/task/complete', { task_id: taskId });
    }
};

// 心情日记API
const DiaryAPI = {
    // 获取日记列表
    async getList(page = 1, pageSize = 20) {
        return api.get('/diary/list', { page, page_size: pageSize });
    },
    
    // 发布日记
    async add(content, moodTag, location = {}) {
        return api.post('/diary/add', { content, mood_tag: moodTag, ...location });
    },
    
    // 评论日记
    async addComment(diaryId, content) {
        return api.post('/diary/comment', { diary_id: diaryId, content });
    },
    
    // 获取日记评论
    async getComments(diaryId) {
        return api.get(`/diary/${diaryId}/comments`);
    }
};

// 散步API
const WalkAPI = {
    // 开始散步
    async startWalk(scene) {
        return api.post('/walk/start', { scene });
    },
    
    // 获取散步场景
    async getScenes() {
        return api.get('/walk/scenes');
    }
};

// 纪念日API
const AnniversaryAPI = {
    // 获取纪念日列表
    async getList() {
        return api.get('/anniversary/list');
    },
    
    // 添加纪念日
    async add(data) {
        return api.post('/anniversary/add', data);
    },
    
    // 删除纪念日
    async delete(id) {
        return api.delete('/anniversary/delete', { id });
    }
};

// 经期记录API
const PeriodAPI = {
    // 获取记录列表
    async getRecords() {
        return api.get('/period/records');
    },
    
    // 添加记录
    async add(data) {
        return api.post('/period/add', data);
    },
    
    // 预测下次经期
    async predict() {
        return api.get('/period/predict');
    }
};

// 签到API
const CheckinAPI = {
    async dailyCheckin() {
        return api.post('/checkin');
    }
};

// 资产API
const AssetAPI = {
    async getAssets() {
        return api.get('/assets');
    }
};

// 游戏奖励API
const GameAPI = {
    async claimReward(type) {
        return api.post('/game/rewards/claim', { type });
    }
};

// 工具函数
const Utils = {
    // 显示Toast
    showToast(message, duration = 2000) {
        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.textContent = message;
        document.body.appendChild(toast);
        
        setTimeout(() => {
            toast.remove();
        }, duration);
    },
    
    // 格式化日期
    formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('zh-CN', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
    },
    
    // 计算天数差
    daysUntil(dateStr) {
        const target = new Date(dateStr);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        target.setHours(0, 0, 0, 0);
        return Math.ceil((target - today) / (1000 * 60 * 60 * 24));
    },
    
    // 格式化恋爱天数
    formatLoveDays(startDate) {
        const start = new Date(startDate);
        const today = new Date();
        const diff = Math.floor((today - start) / (1000 * 60 * 60 * 24));
        return diff;
    },
    
    // 随机暖心台词
    getRandomMessage(type) {
        const messages = {
            petting: [
                '宠物发出满足的呼噜声~',
                '轻轻抚摸，宠物眯起了眼睛',
                '你的手好温暖，宠物很享受',
                '宠物蹭了蹭你的手心'
            ],
            feed: [
                '宠物开心地吃完了食物！',
                '宠物吃得肚子圆滚滚的~',
                '宠物舔了舔嘴巴，很满足呢！'
            ],
            play: [
                '宠物和你玩得很开心！',
                '跳跃、翻滚，宠物兴奋极了！',
                '一起玩耍的时光最快乐~'
            ]
        };
        
        const arr = messages[type] || messages.petting;
        return arr[Math.floor(Math.random() * arr.length)];
    },
    
    // 检查登录状态
    checkAuth() {
        if (!TokenManager.isLoggedIn()) {
            window.location.href = 'login.html';
            return false;
        }
        return true;
    }
};

// 星座计算
const ConstellationCalc = {
    getConstellation(month, day) {
        const constellations = [
            { name: '水瓶座', start: [1, 20], end: [2, 18] },
            { name: '双鱼座', start: [2, 19], end: [3, 20] },
            { name: '白羊座', start: [3, 21], end: [4, 19] },
            { name: '金牛座', start: [4, 20], end: [5, 20] },
            { name: '双子座', start: [5, 21], end: [6, 21] },
            { name: '巨蟹座', start: [6, 22], end: [7, 22] },
            { name: '狮子座', start: [7, 23], end: [8, 22] },
            { name: '处女座', start: [8, 23], end: [9, 22] },
            { name: '天秤座', start: [9, 23], end: [10, 23] },
            { name: '天蝎座', start: [10, 24], end: [11, 22] },
            { name: '射手座', start: [11, 23], end: [12, 21] },
            { name: '摩羯座', start: [12, 22], end: [1, 19] }
        ];
        
        for (const c of constellations) {
            if ((month === c.start[0] && day >= c.start[1]) ||
                (month === c.end[0] && day <= c.end[1])) {
                return c.name;
            }
        }
        return '未知';
    }
};

// 导出到全局
window.api = api;
window.AuthAPI = AuthAPI;
window.PetAPI = PetAPI;
window.HouseAPI = HouseAPI;
window.PartnerAPI = PartnerAPI;
window.DiaryAPI = DiaryAPI;
window.WalkAPI = WalkAPI;
window.AnniversaryAPI = AnniversaryAPI;
window.PeriodAPI = PeriodAPI;
window.CheckinAPI = CheckinAPI;
window.AssetAPI = AssetAPI;
window.GameAPI = GameAPI;
window.Utils = Utils;
window.TokenManager = TokenManager;
window.ConstellationCalc = ConstellationCalc;
