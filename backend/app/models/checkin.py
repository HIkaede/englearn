from datetime import datetime
from app import db


class CheckIn(db.Model):
    """打卡记录模型"""
    __tablename__ = 'checkins'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # 打卡日期
    checkin_date = db.Column(db.Date, nullable=False)
    
    # 当日学习统计
    words_learned = db.Column(db.Integer, default=0)  # 学习新单词数
    words_reviewed = db.Column(db.Integer, default=0)  # 复习单词数
    study_duration = db.Column(db.Integer, default=0)  # 学习时长（分钟）
    
    # 打卡备注
    note = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 添加唯一约束：每个用户每天只能打卡一次
    __table_args__ = (
        db.UniqueConstraint('user_id', 'checkin_date', name='unique_user_date'),
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'checkin_date': self.checkin_date.isoformat(),
            'words_learned': self.words_learned,
            'words_reviewed': self.words_reviewed,
            'study_duration': self.study_duration,
            'note': self.note,
            'created_at': self.created_at.isoformat(),
        }

