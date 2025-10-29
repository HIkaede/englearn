from datetime import datetime
from app import db


class Word(db.Model):
    """单词模型"""
    __tablename__ = 'words'
    
    id = db.Column(db.Integer, primary_key=True)
    word = db.Column(db.String(100), unique=True, nullable=False, index=True)
    pronunciation_us = db.Column(db.String(100))  # 美式发音
    pronunciation_uk = db.Column(db.String(100))  # 英式发音
    audio_url_us = db.Column(db.String(255))  # 美式发音音频
    audio_url_uk = db.Column(db.String(255))  # 英式发音音频
    
    # 词性和释义（JSON格式存储多个释义）
    part_of_speech = db.Column(db.Text)  # 如：n. v. adj.
    definition = db.Column(db.Text, nullable=False)  # 中文释义
    
    # 难度等级（1-10）
    difficulty = db.Column(db.Integer, default=5)
    
    # 词频（使用频率）
    frequency = db.Column(db.Integer, default=0)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    examples = db.relationship('WordExample', backref='word', lazy='dynamic', cascade='all, delete-orphan')
    learning_records = db.relationship('LearningRecord', backref='word', lazy='dynamic')
    
    def to_dict(self, include_examples=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'word': self.word,
            'pronunciation_us': self.pronunciation_us,
            'pronunciation_uk': self.pronunciation_uk,
            'audio_url_us': self.audio_url_us,
            'audio_url_uk': self.audio_url_uk,
            'part_of_speech': self.part_of_speech,
            'definition': self.definition,
            'difficulty': self.difficulty,
            'frequency': self.frequency,
        }
        
        if include_examples:
            data['examples'] = [example.to_dict() for example in self.examples.all()]
        
        return data


class WordExample(db.Model):
    """单词例句模型"""
    __tablename__ = 'word_examples'
    
    id = db.Column(db.Integer, primary_key=True)
    word_id = db.Column(db.Integer, db.ForeignKey('words.id'), nullable=False)
    
    # 例句
    sentence_en = db.Column(db.Text, nullable=False)  # 英文例句
    sentence_cn = db.Column(db.Text, nullable=False)  # 中文翻译
    
    # 来源（新闻、文章等）
    source = db.Column(db.String(255))
    source_url = db.Column(db.String(255))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'sentence_en': self.sentence_en,
            'sentence_cn': self.sentence_cn,
            'source': self.source,
            'source_url': self.source_url,
        }

