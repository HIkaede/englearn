# 部署指南

## 开发环境部署

### 前置要求

- Python 3.8+
- Node.js 14+
- SQLite（开发环境）或 PostgreSQL/MySQL（生产环境）

### 后端部署

1. **克隆项目**
```bash
git clone <repository-url>
cd englearn/backend
```

2. **创建虚拟环境**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
cp .env.example .env
```

编辑 `.env` 文件：
```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
DATABASE_URL=sqlite:///englearn.db
```

5. **初始化数据库**
```bash
# 数据库会在首次运行时自动创建
python run.py
```

6. **启动开发服务器**
```bash
python run.py
```

服务器将在 http://localhost:5000 运行

### 前端部署

1. **进入前端目录**
```bash
cd ../frontend
```

2. **安装依赖**
```bash
npm install
# 或使用 yarn
yarn install
```

3. **配置环境变量（可选）**

创建 `.env.local` 文件：
```env
VUE_APP_API_BASE_URL=http://localhost:5000/api
```

4. **启动开发服务器**
```bash
npm run serve
# 或使用 yarn
yarn serve
```

应用将在 http://localhost:8080 运行

## 生产环境部署

### 后端生产部署

#### 使用 Gunicorn

1. **安装 Gunicorn**
```bash
pip install gunicorn
```

2. **创建 Gunicorn 配置**

创建 `gunicorn_config.py`:
```python
bind = "0.0.0.0:5000"
workers = 4
worker_class = "sync"
timeout = 120
accesslog = "logs/access.log"
errorlog = "logs/error.log"
loglevel = "info"
```

3. **启动服务**
```bash
gunicorn -c gunicorn_config.py run:app
```

#### 使用 Nginx 反向代理

1. **安装 Nginx**
```bash
# Ubuntu/Debian
sudo apt install nginx

# CentOS/RHEL
sudo yum install nginx
```

2. **配置 Nginx**

创建 `/etc/nginx/sites-available/englearn`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /api {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location / {
        root /var/www/englearn/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

3. **启用配置**
```bash
sudo ln -s /etc/nginx/sites-available/englearn /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 使用 Systemd 服务

创建 `/etc/systemd/system/englearn.service`:
```ini
[Unit]
Description=EngLearn Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/englearn/backend
Environment="PATH=/var/www/englearn/backend/venv/bin"
ExecStart=/var/www/englearn/backend/venv/bin/gunicorn -c gunicorn_config.py run:app

[Install]
WantedBy=multi-user.target
```

启用服务：
```bash
sudo systemctl daemon-reload
sudo systemctl start englearn
sudo systemctl enable englearn
```

### 前端生产部署

1. **构建生产版本**
```bash
cd frontend
npm run build
```

构建产物在 `dist/` 目录

2. **部署静态文件**

将 `dist/` 目录内容复制到 Web 服务器：
```bash
sudo cp -r dist/* /var/www/englearn/frontend/dist/
```

### 数据库配置

#### PostgreSQL

1. **安装 PostgreSQL**
```bash
sudo apt install postgresql postgresql-contrib
```

2. **创建数据库和用户**
```bash
sudo -u postgres psql

CREATE DATABASE englearn;
CREATE USER englearn_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE englearn TO englearn_user;
\q
```

3. **安装 Python PostgreSQL 驱动**
```bash
pip install psycopg2-binary
```

4. **更新配置**
```env
DATABASE_URL=postgresql://englearn_user:your_password@localhost/englearn
```

#### MySQL

1. **安装 MySQL**
```bash
sudo apt install mysql-server
```

2. **创建数据库和用户**
```bash
sudo mysql

CREATE DATABASE englearn CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'englearn_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON englearn.* TO 'englearn_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

3. **安装 Python MySQL 驱动**
```bash
pip install pymysql
```

4. **更新配置**
```env
DATABASE_URL=mysql+pymysql://englearn_user:your_password@localhost/englearn
```

## Docker 部署

### Dockerfile - 后端

创建 `backend/Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-c", "gunicorn_config.py", "run:app"]
```

### Dockerfile - 前端

创建 `frontend/Dockerfile`:
```dockerfile
FROM node:14 as build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80
```

### Docker Compose

创建 `docker-compose.yml`:
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - DATABASE_URL=postgresql://englearn_user:password@db:5432/englearn
    depends_on:
      - db
    volumes:
      - ./backend:/app

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=englearn
      - POSTGRES_USER=englearn_user
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

启动服务：
```bash
docker-compose up -d
```

## SSL/HTTPS 配置

使用 Let's Encrypt 免费证书：

1. **安装 Certbot**
```bash
sudo apt install certbot python3-certbot-nginx
```

2. **获取证书**
```bash
sudo certbot --nginx -d your-domain.com
```

3. **自动续期**
```bash
sudo certbot renew --dry-run
```

## 监控和日志

### 日志配置

1. **后端日志**

在 `config.py` 中配置：
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

2. **Nginx 日志**

访问日志：`/var/log/nginx/access.log`
错误日志：`/var/log/nginx/error.log`

### 监控工具

推荐使用：
- **Prometheus + Grafana**：系统监控
- **Sentry**：错误追踪
- **ELK Stack**：日志分析

## 备份策略

### 数据库备份

#### PostgreSQL
```bash
pg_dump -U englearn_user -h localhost englearn > backup_$(date +%Y%m%d).sql
```

#### MySQL
```bash
mysqldump -u englearn_user -p englearn > backup_$(date +%Y%m%d).sql
```

### 定时备份

创建 cron 任务：
```bash
crontab -e

# 每天凌晨2点备份
0 2 * * * /path/to/backup_script.sh
```

## 性能优化

1. **启用 Gzip 压缩**（Nginx）
2. **配置缓存策略**
3. **使用 CDN** 加速静态资源
4. **数据库索引优化**
5. **Redis 缓存**（可选）

## 安全建议

1. **定期更新依赖**
2. **使用强密码**
3. **配置防火墙**
4. **启用 HTTPS**
5. **限制 API 请求频率**
6. **定期备份数据**

## 故障排查

### 常见问题

1. **数据库连接失败**
   - 检查数据库服务是否运行
   - 验证连接字符串

2. **前端无法访问后端**
   - 检查 CORS 配置
   - 验证 API 地址

3. **静态文件 404**
   - 检查 Nginx 配置
   - 验证文件路径

## 联系支持

如遇到部署问题，请提交 Issue 或联系技术支持。

