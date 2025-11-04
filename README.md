# englearn
## 功能
### 单词学习模块
- 情景学习：为每个单词提供例子（如：短文/新闻集成）
- 艾宾浩斯曲线复习：在学习后的第1天、第2天、第4天、第7天...自动安排复习
- 个性化配置机制：用户自己决定一日学习多少单词
- 提醒机制：提醒用户背单词
- 听力训练使用听力训练的音频帮助用户提高英语的听写能力
### 趣味性机制
- 每日打卡机制
- 单词PK模式
### 拓展功能
- 交流/讨论区
- 单词速查
- 锁屏背单词
- OCR 划词取词与实景翻译

## Docker 部署

### 前置要求
- Docker
- Docker Compose

### 部署步骤
1. 克隆项目：
   ```bash
   git clone https://github.com/HIkaede/englearn.git
   cd englearn
   ```

2. 复制环境变量文件：
   ```bash
   cp .env.example .env
   ```

3. 编辑 `.env` 文件，设置你的密钥：
   ```bash
   SECRET_KEY=your-super-secret-key-here
   JWT_SECRET_KEY=your-jwt-secret-key-here
   FLASK_ENV=production
   DATABASE_URL=sqlite:////app/database/englearn.db
   ```

4. 构建并启动服务：
   ```bash
   docker-compose up --build
   ```

5. 访问应用：
   打开浏览器访问 `http://localhost`

### 数据持久化
数据库文件存储在 `./database` 目录中，通过 Docker volume 持久化。

### 环境变量
- `SECRET_KEY`: Flask 应用密钥
- `JWT_SECRET_KEY`: JWT 令牌密钥
- `FLASK_ENV`: 环境配置 (development/production)
- `DATABASE_URL`: 数据库连接字符串
