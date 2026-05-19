-- 伴宠小程序 MySQL 8.0 数据库建表SQL
-- 完整数据库设计，支持多用户、双人共养、云端数据持久化

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 表1：用户表
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL COMMENT '用户名',
  `password` varchar(255) NOT NULL COMMENT '密码（加密存储）',
  `nickname` varchar(50) DEFAULT NULL COMMENT '昵称',
  `avatar` varchar(255) DEFAULT NULL COMMENT '头像URL',
  `gender` enum('male','female','secret') DEFAULT 'secret' COMMENT '性别',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- ----------------------------
-- 表2：宠物表
-- ----------------------------
DROP TABLE IF EXISTS `pets`;
CREATE TABLE `pets` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '所属用户ID',
  `pet_type` enum('cat','dog','rabbit','turtle') NOT NULL DEFAULT 'cat' COMMENT '宠物类型',
  `pet_name` varchar(50) NOT NULL COMMENT '宠物昵称',
  `gender` enum('male','female','secret') DEFAULT 'secret' COMMENT '宠物性别',
  `birthday` date DEFAULT NULL COMMENT '宠物生日',
  `constellation` varchar(20) DEFAULT NULL COMMENT '星座',
  `appearance` text COMMENT '外观配置JSON（眼睛、腮红、嘴巴等）',
  `accessories` text COMMENT '配饰配置JSON（帽子、眼镜、衣服等）',
  `background` varchar(50) DEFAULT 'default' COMMENT '背景风格',
  `mood` int DEFAULT 100 COMMENT '心情值 0-100',
  `intimacy` int DEFAULT 0 COMMENT '亲密度 0-100',
  `health` int DEFAULT 100 COMMENT '健康值 0-100',
  `hunger` int DEFAULT 100 COMMENT '饱食度 0-100',
  `cleanliness` int DEFAULT 100 COMMENT '清洁度 0-100',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `pets_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物表';

-- ----------------------------
-- 表3：双人绑定关系表
-- ----------------------------
DROP TABLE IF EXISTS `partner_bindings`;
CREATE TABLE `partner_bindings` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `partner_id` int NOT NULL COMMENT '伴侣用户ID',
  `pet_id` int DEFAULT NULL COMMENT '共养宠物ID',
  `bind_code` varchar(50) DEFAULT NULL COMMENT '绑定码',
  `status` enum('pending','active','cancelled') DEFAULT 'pending' COMMENT '绑定状态',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_bind` (`user_id`,`partner_id`),
  KEY `user_id` (`user_id`),
  KEY `partner_id` (`partner_id`),
  CONSTRAINT `partner_bindings_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `partner_bindings_ibfk_2` FOREIGN KEY (`partner_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='双人绑定关系表';

-- ----------------------------
-- 表4：用户资产表（贝壳货币）
-- ----------------------------
DROP TABLE IF EXISTS `user_assets`;
CREATE TABLE `user_assets` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `shell_coin` int DEFAULT 100 COMMENT '贝壳币数量',
  `total_login_days` int DEFAULT 0 COMMENT '累计登录天数',
  `last_login_date` date DEFAULT NULL COMMENT '最后登录日期',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `user_assets_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户资产表';

-- ----------------------------
-- 表5：每日签到记录表
-- ----------------------------
DROP TABLE IF EXISTS `daily_checkins`;
CREATE TABLE `daily_checkins` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `checkin_date` date NOT NULL COMMENT '签到日期',
  `reward_shells` int DEFAULT 10 COMMENT '奖励贝壳数',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `unique_checkin` (`user_id`,`checkin_date`),
  CONSTRAINT `daily_checkins_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日签到记录表';

-- ----------------------------
-- 表6：宠物小屋装扮表
-- ----------------------------
DROP TABLE IF EXISTS `pet_houses`;
CREATE TABLE `pet_houses` (
  `id` int NOT NULL AUTO_INCREMENT,
  `pet_id` int NOT NULL COMMENT '宠物ID',
  `style` enum('simple','cozy','vacation','punk') DEFAULT 'simple' COMMENT '小屋风格',
  `furniture_layout` text COMMENT '家具布局JSON',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `pet_id` (`pet_id`),
  CONSTRAINT `pet_houses_ibfk_1` FOREIGN KEY (`pet_id`) REFERENCES `pets` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物小屋装扮表';

-- ----------------------------
-- 表7：家具商店表
-- ----------------------------
DROP TABLE IF EXISTS `furniture_items`;
CREATE TABLE `furniture_items` (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL COMMENT '家具名称',
  `category` enum('bed','table','chair','decoration','plant','toy') NOT NULL COMMENT '家具类别',
  `price` int NOT NULL COMMENT '价格（贝壳）',
  `image` varchar(255) DEFAULT NULL COMMENT '家具图片',
  `style` enum('simple','cozy','vacation','punk') DEFAULT 'simple' COMMENT '适配风格',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='家具商店表';

-- ----------------------------
-- 表8：宠物行为记录表
-- ----------------------------
DROP TABLE IF EXISTS `pet_behaviors`;
CREATE TABLE `pet_behaviors` (
  `id` int NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `pet_id` int NOT NULL COMMENT '宠物ID',
  `behavior_type` enum('feed','bath','clean','play','pet','sleep','draw','eat_snack','listen_music') NOT NULL COMMENT '行为类型',
  `behavior_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '行为时间',
  `mood_change` int DEFAULT 0 COMMENT '心情变化值',
  `intimacy_change` int DEFAULT 0 COMMENT '亲密度变化值',
  `health_change` int DEFAULT 0 COMMENT '健康值变化',
  KEY `pet_id` (`pet_id`),
  CONSTRAINT `pet_behaviors_ibfk_1` FOREIGN KEY (`pet_id`) REFERENCES `pets` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='宠物行为记录表';

-- ----------------------------
-- 表9：双人问答表
-- ----------------------------
DROP TABLE IF EXISTS `couple_questions`;
CREATE TABLE `couple_questions` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '提问用户ID',
  `question` text NOT NULL COMMENT '问题内容',
  `answer` text DEFAULT NULL COMMENT '回答内容',
  `partner_answer` text DEFAULT NULL COMMENT '伴侣回答',
  `status` enum('pending','both_answered') DEFAULT 'pending' COMMENT '状态',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `answered_at` datetime DEFAULT NULL,
  KEY `user_id` (`user_id`),
  CONSTRAINT `couple_questions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='双人问答表';

-- ----------------------------
-- 表10：双人任务表
-- ----------------------------
DROP TABLE IF EXISTS `couple_tasks`;
CREATE TABLE `couple_tasks` (
  `id` int NOT NULL AUTO_INCREMENT,
  `binding_id` int NOT NULL COMMENT '绑定关系ID',
  `task_name` varchar(200) NOT NULL COMMENT '任务名称',
  `task_description` text COMMENT '任务描述',
  `reward_shells` int DEFAULT 10 COMMENT '奖励贝壳',
  `status` enum('pending','completed') DEFAULT 'pending' COMMENT '状态',
  `completed_at` datetime DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `binding_id` (`binding_id`),
  CONSTRAINT `couple_tasks_ibfk_1` FOREIGN KEY (`binding_id`) REFERENCES `partner_bindings` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='双人任务表';

-- ----------------------------
-- 表11：心情日记表
-- ----------------------------
DROP TABLE IF EXISTS `mood_diaries`;
CREATE TABLE `mood_diaries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '发布用户ID',
  `content` text NOT NULL COMMENT '日记内容',
  `mood_tag` varchar(50) DEFAULT NULL COMMENT '心情标签',
  `location_lat` decimal(10,8) DEFAULT NULL COMMENT '纬度',
  `location_lng` decimal(11,8) DEFAULT NULL COMMENT '经度',
  `location_name` varchar(200) DEFAULT NULL COMMENT '位置名称',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `user_id` (`user_id`),
  CONSTRAINT `mood_diaries_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='心情日记表';

-- ----------------------------
-- 表12：日记评论表
-- ----------------------------
DROP TABLE IF EXISTS `diary_comments`;
CREATE TABLE `diary_comments` (
  `id` int NOT NULL AUTO_INCREMENT,
  `diary_id` int NOT NULL COMMENT '日记ID',
  `user_id` int NOT NULL COMMENT '评论用户ID',
  `content` text NOT NULL COMMENT '评论内容',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `diary_id` (`diary_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `diary_comments_ibfk_1` FOREIGN KEY (`diary_id`) REFERENCES `mood_diaries` (`id`) ON DELETE CASCADE,
  CONSTRAINT `diary_comments_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='日记评论表';

-- ----------------------------
-- 表13：散步记录表
-- ----------------------------
DROP TABLE IF EXISTS `walk_records`;
CREATE TABLE `walk_records` (
  `id` int NOT NULL AUTO_INCREMENT,
  `pet_id` int NOT NULL COMMENT '宠物ID',
  `scene` varchar(50) DEFAULT 'park' COMMENT '场景类型',
  `distance` int DEFAULT 0 COMMENT '行走距离（米）',
  `duration` int DEFAULT 0 COMMENT '散步时长（秒）',
  `shells_earned` int DEFAULT 0 COMMENT '获得贝壳',
  `events_triggered` text COMMENT '触发事件JSON',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `pet_id` (`pet_id`),
  CONSTRAINT `walk_records_ibfk_1` FOREIGN KEY (`pet_id`) REFERENCES `pets` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='散步记录表';

-- ----------------------------
-- 表14：纪念日表
-- ----------------------------
DROP TABLE IF EXISTS `anniversaries`;
CREATE TABLE `anniversaries` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `title` varchar(200) NOT NULL COMMENT '纪念日标题',
  `date` date NOT NULL COMMENT '日期',
  `type` enum('love','birthday','custom') DEFAULT 'custom' COMMENT '类型',
  `is_love_start` tinyint(1) DEFAULT 0 COMMENT '是否恋爱起始日',
  `reminder_days` int DEFAULT 7 COMMENT '提醒天数',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `user_id` (`user_id`),
  CONSTRAINT `anniversaries_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='纪念日表';

-- ----------------------------
-- 表15：经期记录表
-- ----------------------------
DROP TABLE IF EXISTS `period_records`;
CREATE TABLE `period_records` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `start_date` date NOT NULL COMMENT '开始日期',
  `end_date` date DEFAULT NULL COMMENT '结束日期',
  `cycle_length` int DEFAULT 28 COMMENT '周期长度',
  `period_length` int DEFAULT 5 COMMENT '经期长度',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `user_id` (`user_id`),
  CONSTRAINT `period_records_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='经期记录表';

-- ----------------------------
-- 表16：游戏奖励表
-- ----------------------------
DROP TABLE IF EXISTS `game_rewards`;
CREATE TABLE `game_rewards` (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `reward_type` enum('shell','furniture','accessory') NOT NULL COMMENT '奖励类型',
  `reward_id` int DEFAULT NULL COMMENT '奖励ID',
  `source` varchar(100) NOT NULL COMMENT '来源（任务/游戏/签到等）',
  `quantity` int DEFAULT 1 COMMENT '数量',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  KEY `user_id` (`user_id`),
  CONSTRAINT `game_rewards_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='游戏奖励表';

-- ----------------------------
-- 初始化家具数据
-- ----------------------------
INSERT INTO `furniture_items` (`name`, `category`, `price`, `style`) VALUES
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
('吉他', 'toy', 50, 'punk');

SET FOREIGN_KEY_CHECKS = 1;
