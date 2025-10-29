from datetime import datetime
from app import db
import bcrypt


class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    nickname = db.Column(db.String(80))
    avatar = db.Column(db.String(255))
    
    # 学习配置
    daily_word_target = db.Column(db.Integer, default=20)  # 每日学习单词目标
    reminder_enabled = db.Column(db.Boolean, default=True)  # 是否启用提醒
    reminder_time = db.Column(db.Time)  # 提醒时间
    
    # 统计信息
    total_words_learned = db.Column(db.Integer, default=0)  # 总学习单词数
    total_days_checkin = db.Column(db.Integer, default=0)  # 总打卡天数
    continuous_days = db.Column(db.Integer, default=0)  # 连续打卡天数
    total_pk_wins = db.Column(db.Integer, default=0)  # PK胜利次数
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    learning_records = db.relationship('LearningRecord', backref='user', lazy='dynamic')
    review_schedules = db.relationship('ReviewSchedule', backref='user', lazy='dynamic')
    checkins = db.relationship('CheckIn', backref='user', lazy='dynamic')
    pk_matches = db.relationship('PKMatch', foreign_keys='PKMatch.challenger_id', backref='challenger', lazy='dynamic')
    posts = db.relationship('Post', backref='author', lazy='dynamic')
    comments = db.relationship('Comment', backref='author', lazy='dynamic')
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """验证密码"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'daily_word_target': self.daily_word_target,
            'reminder_enabled': self.reminder_enabled,
            'reminder_time': self.reminder_time.strftime('%H:%M') if self.reminder_time else None,
            'total_words_learned': self.total_words_learned,
            'total_days_checkin': self.total_days_checkin,
            'continuous_days': self.continuous_days,
            'total_pk_wins': self.total_pk_wins,
            'created_at': self.created_at.isoformat(),
        }

