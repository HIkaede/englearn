# syntax=docker/dockerfile:1
FROM python:3.11-alpine AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN sed -i 's|https://dl-cdn.alpinelinux.org|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apk/repositories

RUN apk add --no-cache \
    build-base \
    libffi-dev \
    jpeg-dev \
    zlib-dev

COPY backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY backend/ .

RUN mkdir -p /data

EXPOSE 5000

CMD ["gunicorn", "run:app", "-b", "0.0.0.0:5000"]
