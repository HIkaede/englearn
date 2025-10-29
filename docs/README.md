# EngLearn - 智能英语学习平台

一个功能完整的英语单词学习Web应用，基于艾宾浩斯遗忘曲线的智能复习系统。

## 功能特性

### 🎯 核心学习功能

#### 1. 单词学习模块
- **情景学习**：每个单词配有例句和场景
- **艾宾浩斯曲线复习**：在学习后的第1、2、4、7、15、30天自动安排复习
- **个性化配置**：用户可自定义每日学习单词数量（5-200个）
- **学习提醒**：可设置每日学习提醒时间
- **听力训练**：支持单词发音（美式/英式）

#### 2. 复习系统
- 基于艾宾浩斯遗忘曲线的智能复习算法
- 自动生成复习计划
- 根据掌握程度调整复习频率
- 支持5级掌握程度评估

### 🎮 趣味性机制

#### 3. 每日打卡
- 记录每日学习情况
- 连续打卡天数统计
- 打卡日历可视化
- 学习时长统计

#### 4. 单词PK模式
- 随机匹配对手
- 实时对战
- 排行榜系统
- 胜场统计

### 🔧 拓展功能

#### 5. 交流讨论区
- 发帖讨论
- 评论互动
- 分类管理（讨论/问题/分享）
- 点赞系统

#### 6. 单词速查
- 快速搜索单词
- 模糊匹配
- 热门单词推荐

## 技术栈

### 后端
- **框架**：Flask 3.0
- **数据库**：SQLite（可切换至PostgreSQL/MySQL）
- **认证**：JWT (Flask-JWT-Extended)
- **ORM**：SQLAlchemy
- **跨域**：Flask-CORS

### 前端
- **框架**：Vue 3
- **路由**：Vue Router 4
- **状态管理**：Pinia
- **UI组件**：Element Plus
- **HTTP客户端**：Axios

## 项目结构

```
englearn/
├── backend/                 # 后端Flask应用
│   ├── app/
│   │   ├── models/         # 数据库模型
│   │   ├── routes/         # API路由
│   │   ├── services/       # 业务逻辑服务
│   │   └── utils/          # 工具函数
│   ├── config.py           # 配置文件
│   ├── run.py              # 启动文件
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端Vue应用
│   ├── src/
│   │   ├── api/           # API接口
│   │   ├── components/    # Vue组件
│   │   ├── views/         # 页面视图
│   │   ├── router/        # 路由配置
│   │   ├── store/         # 状态管理
│   │   └── utils/         # 工具函数
│   ├── public/            # 静态资源
│   └── package.json       # Node依赖
├── database/              # 数据库文件
└── docs/                  # 项目文档
```

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 14+
- npm 或 yarn

### 后端启动

1. 进入后端目录
```bash
cd backend
```

2. 创建虚拟环境
```bash
python -m venv venv
```

3. 激活虚拟环境
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. 安装依赖
```bash
pip install -r requirements.txt
```

5. 配置环境变量（可选）
```bash
cp .env.example .env
# 编辑.env文件，设置SECRET_KEY等
```

6. 启动服务器
```bash
python run.py
```

后端将运行在 http://localhost:5000

### 前端启动

1. 进入前端目录
```bash
cd frontend
```

2. 安装依赖
```bash
npm install
```

3. 启动开发服务器
```bash
npm run serve
```

前端将运行在 http://localhost:8080

## API文档

详见 [API文档](./API.md)

## 数据库设计

详见 [数据库设计文档](./DATABASE.md)

## 艾宾浩斯复习算法

系统使用艾宾浩斯遗忘曲线理论，复习间隔为：
- 第1次复习：1天后
- 第2次复习：2天后
- 第3次复习：4天后
- 第4次复习：7天后
- 第5次复习：15天后
- 第6次复习：30天后

系统会根据用户的答题正确率动态调整复习计划：
- 正确率 < 60%：降低复习阶段
- 正确率 ≥ 60%：按正常流程进行
- 掌握程度达到4级以上且完成4个复习阶段：标记为已掌握

## 开发团队

- 项目创建：AI Assistant
- 技术选型：Vue 3 + Flask + SQLite
- 设计理念：简洁、高效、智能

## 许可证

MIT License

## 贡献指南

欢迎提交Issue和Pull Request！

## 更新日志

### v1.0.0 (2024)
- ✅ 完整的单词学习系统
- ✅ 艾宾浩斯复习算法
- ✅ 打卡和PK功能
- ✅ 讨论区和速查功能
- ✅ 用户认证和个人中心

## 联系方式

如有问题或建议，请提交Issue。

