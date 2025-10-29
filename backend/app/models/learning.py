from datetime import datetime
from app import db


class LearningRecord(db.Model):
    """学习记录模型"""
    __tablename__ = 'learning_records'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    word_id = db.Column(db.Integer, db.ForeignKey('words.id'), nullable=False)
    
    # 学习状态：learning(学习中), reviewing(复习中), mastered(已掌握)
    status = db.Column(db.String(20), default='learning')
    
    # 掌握程度（1-5）
    mastery_level = db.Column(db.Integer, default=0)
    
    # 复习次数
    review_count = db.Column(db.Integer, default=0)
    
    # 正确次数和错误次数
    correct_count = db.Column(db.Integer, default=0)
    wrong_count = db.Column(db.Integer, default=0)
    
    # 首次学习时间
    first_learned_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 最后复习时间
    last_reviewed_at = db.Column(db.DateTime)
    
    # 下次复习时间
    next_review_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self, include_word=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'word_id': self.word_id,
            'status': self.status,
            'mastery_level': self.mastery_level,
            'review_count': self.review_count,
            'correct_count': self.correct_count,
            'wrong_count': self.wrong_count,
            'first_learned_at': self.first_learned_at.isoformat(),
            'last_reviewed_at': self.last_reviewed_at.isoformat() if self.last_reviewed_at else None,
            'next_review_at': self.next_review_at.isoformat() if self.next_review_at else None,
        }
        
        if include_word:
            data['word'] = self.word.to_dict(include_examples=True)
        
        return data


class ReviewSchedule(db.Model):
    """复习计划模型（基于艾宾浩斯曲线）"""
    __tablename__ = 'review_schedules'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    word_id = db.Column(db.Integer, db.ForeignKey('words.id'), nullable=False)
    
    # 复习阶段（0-6，对应艾宾浩斯曲线的各个阶段）
    review_stage = db.Column(db.Integer, default=0)
    
    # 计划复习时间
    scheduled_at = db.Column(db.DateTime, nullable=False)
    
    # 是否已完成
    completed = db.Column(db.Boolean, default=False)
    
    # 完成时间
    completed_at = db.Column(db.DateTime)
    
    # 复习结果：correct(正确), wrong(错误), skipped(跳过)
    result = db.Column(db.String(20))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self, include_word=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'word_id': self.word_id,
            'review_stage': self.review_stage,
            'scheduled_at': self.scheduled_at.isoformat(),
            'completed': self.completed,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'result': self.result,
        }
        
        if include_word:
            from app.models.word import Word
            word = Word.query.get(self.word_id)
            if word:
                data['word'] = word.to_dict(include_examples=True)
        
        return data

