# 数据库设计文档

## 数据库表结构

### 1. Users（用户表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| username | String(80) | 用户名 | UNIQUE, NOT NULL, INDEX |
| email | String(120) | 邮箱 | UNIQUE, NOT NULL, INDEX |
| password_hash | String(255) | 密码哈希 | NOT NULL |
| nickname | String(80) | 昵称 | |
| avatar | String(255) | 头像URL | |
| daily_word_target | Integer | 每日学习目标 | DEFAULT 20 |
| reminder_enabled | Boolean | 是否启用提醒 | DEFAULT TRUE |
| reminder_time | Time | 提醒时间 | |
| total_words_learned | Integer | 总学习单词数 | DEFAULT 0 |
| total_days_checkin | Integer | 总打卡天数 | DEFAULT 0 |
| continuous_days | Integer | 连续打卡天数 | DEFAULT 0 |
| total_pk_wins | Integer | PK胜利次数 | DEFAULT 0 |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |
| updated_at | DateTime | 更新时间 | DEFAULT CURRENT_TIMESTAMP |

### 2. Words（单词表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| word | String(100) | 单词 | UNIQUE, NOT NULL, INDEX |
| pronunciation_us | String(100) | 美式发音 | |
| pronunciation_uk | String(100) | 英式发音 | |
| audio_url_us | String(255) | 美式音频URL | |
| audio_url_uk | String(255) | 英式音频URL | |
| part_of_speech | Text | 词性 | |
| definition | Text | 释义 | NOT NULL |
| difficulty | Integer | 难度等级(1-10) | DEFAULT 5 |
| frequency | Integer | 词频 | DEFAULT 0 |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |

### 3. WordExamples（单词例句表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| word_id | Integer | 单词ID | FK(words.id), NOT NULL |
| sentence_en | Text | 英文例句 | NOT NULL |
| sentence_cn | Text | 中文翻译 | NOT NULL |
| source | String(255) | 来源 | |
| source_url | String(255) | 来源URL | |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |

### 4. LearningRecords（学习记录表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| user_id | Integer | 用户ID | FK(users.id), NOT NULL |
| word_id | Integer | 单词ID | FK(words.id), NOT NULL |
| status | String(20) | 状态 | DEFAULT 'learning' |
| mastery_level | Integer | 掌握程度(1-5) | DEFAULT 0 |
| review_count | Integer | 复习次数 | DEFAULT 0 |
| correct_count | Integer | 正确次数 | DEFAULT 0 |
| wrong_count | Integer | 错误次数 | DEFAULT 0 |
| first_learned_at | DateTime | 首次学习时间 | DEFAULT CURRENT_TIMESTAMP |
| last_reviewed_at | DateTime | 最后复习时间 | |
| next_review_at | DateTime | 下次复习时间 | |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |
| updated_at | DateTime | 更新时间 | DEFAULT CURRENT_TIMESTAMP |

**状态说明：**
- learning: 学习中
- reviewing: 复习中
- mastered: 已掌握

### 5. ReviewSchedules（复习计划表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| user_id | Integer | 用户ID | FK(users.id), NOT NULL |
| word_id | Integer | 单词ID | FK(words.id), NOT NULL |
| review_stage | Integer | 复习阶段(0-6) | DEFAULT 0 |
| scheduled_at | DateTime | 计划时间 | NOT NULL |
| completed | Boolean | 是否完成 | DEFAULT FALSE |
| completed_at | DateTime | 完成时间 | |
| result | String(20) | 结果 | |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |

**复习阶段：**
- 0: 1天后
- 1: 2天后
- 2: 4天后
- 3: 7天后
- 4: 15天后
- 5: 30天后

### 6. CheckIns（打卡记录表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| user_id | Integer | 用户ID | FK(users.id), NOT NULL |
| checkin_date | Date | 打卡日期 | NOT NULL |
| words_learned | Integer | 学习单词数 | DEFAULT 0 |
| words_reviewed | Integer | 复习单词数 | DEFAULT 0 |
| study_duration | Integer | 学习时长(分钟) | DEFAULT 0 |
| note | Text | 备注 | |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |

**唯一约束：** (user_id, checkin_date)

### 7. PKMatches（PK对战表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| challenger_id | Integer | 挑战者ID | FK(users.id), NOT NULL |
| opponent_id | Integer | 对手ID | FK(users.id) |
| match_mode | String(20) | 对战模式 | DEFAULT 'random' |
| status | String(20) | 状态 | DEFAULT 'waiting' |
| word_count | Integer | 单词数量 | DEFAULT 10 |
| time_limit | Integer | 时间限制(秒) | DEFAULT 300 |
| winner_id | Integer | 获胜者ID | FK(users.id) |
| started_at | DateTime | 开始时间 | |
| finished_at | DateTime | 结束时间 | |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |

**状态说明：**
- waiting: 等待中
- ongoing: 进行中
- finished: 已完成
- cancelled: 已取消

### 8. PKRecords（PK答题记录表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| match_id | Integer | 对战ID | FK(pk_matches.id), NOT NULL |
| user_id | Integer | 用户ID | FK(users.id), NOT NULL |
| word_id | Integer | 单词ID | FK(words.id), NOT NULL |
| is_correct | Boolean | 是否正确 | DEFAULT FALSE |
| time_spent | Integer | 答题时间(秒) | |
| user_answer | String(255) | 用户答案 | |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |

### 9. Posts（论坛帖子表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| user_id | Integer | 用户ID | FK(users.id), NOT NULL |
| title | String(255) | 标题 | NOT NULL |
| content | Text | 内容 | NOT NULL |
| category | String(20) | 分类 | DEFAULT 'discussion' |
| view_count | Integer | 浏览数 | DEFAULT 0 |
| like_count | Integer | 点赞数 | DEFAULT 0 |
| comment_count | Integer | 评论数 | DEFAULT 0 |
| is_pinned | Boolean | 是否置顶 | DEFAULT FALSE |
| is_closed | Boolean | 是否关闭 | DEFAULT FALSE |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |
| updated_at | DateTime | 更新时间 | DEFAULT CURRENT_TIMESTAMP |

**分类说明：**
- discussion: 讨论
- question: 问题
- share: 分享
- other: 其他

### 10. Comments（评论表）

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | Integer | 主键 | PK, AUTO_INCREMENT |
| post_id | Integer | 帖子ID | FK(posts.id), NOT NULL |
| user_id | Integer | 用户ID | FK(users.id), NOT NULL |
| content | Text | 内容 | NOT NULL |
| parent_id | Integer | 父评论ID | FK(comments.id) |
| like_count | Integer | 点赞数 | DEFAULT 0 |
| created_at | DateTime | 创建时间 | DEFAULT CURRENT_TIMESTAMP |
| updated_at | DateTime | 更新时间 | DEFAULT CURRENT_TIMESTAMP |

## 关系说明

### 一对多关系

1. Users → LearningRecords (一个用户有多条学习记录)
2. Users → ReviewSchedules (一个用户有多个复习计划)
3. Users → CheckIns (一个用户有多次打卡)
4. Users → Posts (一个用户可发多个帖子)
5. Users → Comments (一个用户可发多条评论)
6. Words → WordExamples (一个单词有多个例句)
7. Words → LearningRecords (一个单词被多个用户学习)
8. Posts → Comments (一个帖子有多条评论)
9. PKMatches → PKRecords (一场对战有多条答题记录)

### 自引用关系

1. Comments.parent_id → Comments.id (评论回复)

## 索引设计

### 主要索引

1. users.username (UNIQUE)
2. users.email (UNIQUE)
3. words.word (UNIQUE)
4. checkins.(user_id, checkin_date) (UNIQUE)

### 查询优化索引

1. learning_records.(user_id, status)
2. review_schedules.(user_id, scheduled_at, completed)
3. posts.(category, created_at)

## 数据完整性

### 外键约束

所有外键关系都设置了引用完整性约束，确保数据一致性。

### 级联删除

- WordExamples: 删除单词时级联删除其例句
- Comments: 删除帖子时级联删除其评论
- PKRecords: 删除对战时级联删除答题记录

## 性能考虑

1. **分页查询**：所有列表查询都支持分页
2. **索引优化**：在常用查询字段上建立索引
3. **数据归档**：定期归档历史数据
4. **缓存策略**：对热门单词和用户信息进行缓存

## 数据迁移

使用Flask-Migrate进行数据库迁移：

```bash
# 初始化迁移
flask db init

# 生成迁移脚本
flask db migrate -m "描述"

# 执行迁移
flask db upgrade
```

