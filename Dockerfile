# Multi-stage build: Build frontend
FROM node:16 AS build-stage
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build

# Production stage
FROM python:3.9-slim
RUN apt-get update && apt-get install -y \
    nginx \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# Copy frontend build
COPY --from=build-stage /app/frontend/dist /var/www/html

# Copy backend
COPY backend/ /app/backend
WORKDIR /app/backend

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Configure nginx
COPY nginx.conf /etc/nginx/nginx.conf

# Configure supervisor
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Create database directory
RUN mkdir -p /app/database

EXPOSE 80

CMD ["/usr/bin/supervisord"]