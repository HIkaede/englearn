# API 文档

## 基本信息

- 基础URL: `http://localhost:5000/api`
- 认证方式: JWT Bearer Token
- 响应格式: JSON

## 认证相关

### 用户注册
```
POST /auth/register
```

请求体:
```json
{
  "username": "string",
  "email": "string",
  "password": "string"
}
```

响应:
```json
{
  "message": "User registered successfully",
  "access_token": "string",
  "refresh_token": "string",
  "user": {
    "id": 1,
    "username": "string",
    "email": "string",
    "nickname": "string"
  }
}
```

### 用户登录
```
POST /auth/login
```

请求体:
```json
{
  "username": "string",
  "password": "string"
}
```

### 获取用户信息
```
GET /auth/profile
Headers: Authorization: Bearer {token}
```

### 更新用户信息
```
PUT /auth/profile
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "nickname": "string",
  "avatar": "string",
  "daily_word_target": 20,
  "reminder_enabled": true,
  "reminder_time": "09:00"
}
```

## 单词相关

### 获取单词列表
```
GET /words/?page=1&per_page=20&difficulty=3
Headers: Authorization: Bearer {token}
```

响应:
```json
{
  "words": [...],
  "total": 100,
  "page": 1,
  "per_page": 20,
  "pages": 5
}
```

### 获取单词详情
```
GET /words/{word_id}
Headers: Authorization: Bearer {token}
```

## 学习相关

### 获取今日学习任务
```
GET /learning/today
Headers: Authorization: Bearer {token}
```

响应:
```json
{
  "new_words": [...],
  "review_words": [...],
  "total_new": 10,
  "total_review": 5
}
```

### 学习新单词
```
POST /learning/learn
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "word_id": 1
}
```

### 获取学习统计
```
GET /learning/stats
Headers: Authorization: Bearer {token}
```

响应:
```json
{
  "total_words_learned": 100,
  "total_learning": 50,
  "total_reviewing": 30,
  "total_mastered": 20,
  "today_learned": 10,
  "pending_review": 5,
  "daily_target": 20,
  "continuous_days": 7
}
```

## 复习相关

### 提交复习结果
```
POST /review/submit
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "word_id": 1,
  "is_correct": true
}
```

### 获取今日复习任务
```
GET /review/today
Headers: Authorization: Bearer {token}
```

## 打卡相关

### 每日打卡
```
POST /checkin/
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "words_learned": 10,
  "words_reviewed": 5,
  "study_duration": 30,
  "note": "今天学习很认真"
}
```

### 获取今日打卡状态
```
GET /checkin/today
Headers: Authorization: Bearer {token}
```

### 获取打卡统计
```
GET /checkin/stats
Headers: Authorization: Bearer {token}
```

### 获取打卡日历
```
GET /checkin/calendar/{year}/{month}
Headers: Authorization: Bearer {token}
```

## PK相关

### 随机匹配
```
POST /pk/random
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "word_count": 10,
  "time_limit": 300
}
```

### 获取对战单词
```
GET /pk/{match_id}/words
Headers: Authorization: Bearer {token}
```

### 提交答案
```
POST /pk/{match_id}/submit
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "word_id": 1,
  "is_correct": true,
  "time_spent": 5,
  "user_answer": "string"
}
```

### 结束对战
```
POST /pk/{match_id}/finish
Headers: Authorization: Bearer {token}
```

### 获取排行榜
```
GET /pk/leaderboard?limit=10
Headers: Authorization: Bearer {token}
```

## 论坛相关

### 获取帖子列表
```
GET /forum/posts?page=1&per_page=10&category=discussion
Headers: Authorization: Bearer {token}
```

### 创建帖子
```
POST /forum/posts
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "title": "string",
  "content": "string",
  "category": "discussion"
}
```

### 获取帖子详情
```
GET /forum/posts/{post_id}
Headers: Authorization: Bearer {token}
```

### 点赞帖子
```
POST /forum/posts/{post_id}/like
Headers: Authorization: Bearer {token}
```

### 创建评论
```
POST /forum/posts/{post_id}/comments
Headers: Authorization: Bearer {token}
```

请求体:
```json
{
  "content": "string",
  "parent_id": null
}
```

## 搜索相关

### 搜索单词
```
GET /search/words?q=abandon&page=1&per_page=20
Headers: Authorization: Bearer {token}
```

### 快速查词
```
GET /search/words/{word}
Headers: Authorization: Bearer {token}
```

响应:
```json
{
  "found": true,
  "word": {
    "id": 1,
    "word": "abandon",
    "definition": "放弃；抛弃",
    "examples": [...]
  }
}
```

## 错误响应

所有API在出错时返回以下格式：

```json
{
  "error": "错误信息"
}
```

常见HTTP状态码：
- 200: 成功
- 201: 创建成功
- 400: 请求错误
- 401: 未授权（需要登录）
- 403: 禁止访问
- 404: 资源不存在
- 409: 冲突（如用户名已存在）
- 500: 服务器错误

