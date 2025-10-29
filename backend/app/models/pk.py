from datetime import datetime
from app import db


class PKMatch(db.Model):
    """PK对战模型"""
    __tablename__ = 'pk_matches'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # 对战双方
    challenger_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    opponent_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # PK模式：random(随机匹配), friend(好友对战)
    match_mode = db.Column(db.String(20), default='random')
    
    # PK状态：waiting(等待中), ongoing(进行中), finished(已完成), cancelled(已取消)
    status = db.Column(db.String(20), default='waiting')
    
    # 单词数量
    word_count = db.Column(db.Integer, default=10)
    
    # 时间限制（秒）
    time_limit = db.Column(db.Integer, default=300)
    
    # 获胜者
    winner_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # 开始和结束时间
    started_at = db.Column(db.DateTime)
    finished_at = db.Column(db.DateTime)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    records = db.relationship('PKRecord', backref='match', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        """转换为字典"""
        from app.models.user import User
        
        challenger = User.query.get(self.challenger_id)
        opponent = User.query.get(self.opponent_id) if self.opponent_id else None
        winner = User.query.get(self.winner_id) if self.winner_id else None
        
        return {
            'id': self.id,
            'challenger': {
                'id': challenger.id,
                'username': challenger.username,
                'nickname': challenger.nickname,
                'avatar': challenger.avatar,
            } if challenger else None,
            'opponent': {
                'id': opponent.id,
                'username': opponent.username,
                'nickname': opponent.nickname,
                'avatar': opponent.avatar,
            } if opponent else None,
            'match_mode': self.match_mode,
            'status': self.status,
            'word_count': self.word_count,
            'time_limit': self.time_limit,
            'winner': {
                'id': winner.id,
                'username': winner.username,
                'nickname': winner.nickname,
            } if winner else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'finished_at': self.finished_at.isoformat() if self.finished_at else None,
            'created_at': self.created_at.isoformat(),
        }


class PKRecord(db.Model):
    """PK答题记录模型"""
    __tablename__ = 'pk_records'
    
    id = db.Column(db.Integer, primary_key=True)
    match_id = db.Column(db.Integer, db.ForeignKey('pk_matches.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    word_id = db.Column(db.Integer, db.ForeignKey('words.id'), nullable=False)
    
    # 是否答对
    is_correct = db.Column(db.Boolean, default=False)
    
    # 答题时间（秒）
    time_spent = db.Column(db.Integer)
    
    # 用户的答案
    user_answer = db.Column(db.String(255))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'match_id': self.match_id,
            'user_id': self.user_id,
            'word_id': self.word_id,
            'is_correct': self.is_correct,
            'time_spent': self.time_spent,
            'user_answer': self.user_answer,
            'created_at': self.created_at.isoformat(),
        }

