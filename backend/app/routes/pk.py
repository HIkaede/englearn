from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.word import Word
from app.models.pk import PKMatch, PKRecord
from datetime import datetime
from sqlalchemy import func
import random

bp = Blueprint('pk', __name__)


@bp.route('/create', methods=['POST'])
@jwt_required()
def create_match():
    """创建PK对战"""
    user_id = int(get_jwt_identity())
    data = request.get_json() or {}
    
    match = PKMatch(
        challenger_id=user_id,
        match_mode=data.get('match_mode', 'random'),
        word_count=data.get('word_count', 10),
        time_limit=data.get('time_limit', 300)
    )
    
    db.session.add(match)
    db.session.commit()
    
    return jsonify({
        'message': 'Match created successfully',
        'match': match.to_dict()
    }), 201


@bp.route('/join/<int:match_id>', methods=['POST'])
@jwt_required()
def join_match(match_id):
    """加入PK对战"""
    user_id = int(get_jwt_identity())
    
    match = PKMatch.query.get(match_id)
    if not match:
        return jsonify({'error': 'Match not found'}), 404
    
    if match.status != 'waiting':
        return jsonify({'error': 'Match is not available'}), 400
    
    if match.challenger_id == user_id:
        return jsonify({'error': 'Cannot join your own match'}), 400
    
    match.opponent_id = user_id
    match.status = 'ongoing'
    match.started_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Joined match successfully',
        'match': match.to_dict()
    })


@bp.route('/random', methods=['POST'])
@jwt_required()
def random_match():
    """随机匹配对手"""
    user_id = int(get_jwt_identity())
    
    # 查找等待中的匹配（排除自己创建的）
    available_match = PKMatch.query.filter(
        PKMatch.status == 'waiting',
        PKMatch.challenger_id != user_id,
        PKMatch.match_mode == 'random'
    ).first()
    
    if available_match:
        # 加入现有匹配
        available_match.opponent_id = user_id
        available_match.status = 'ongoing'
        available_match.started_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Matched successfully',
            'match': available_match.to_dict()
        })
    else:
        # 创建新匹配等待对手
        data = request.get_json() or {}
        match = PKMatch(
            challenger_id=user_id,
            match_mode='random',
            word_count=data.get('word_count', 10),
            time_limit=data.get('time_limit', 300),
            status='waiting'
        )
        db.session.add(match)
        db.session.commit()
        
        return jsonify({
            'message': 'Waiting for opponent',
            'match': match.to_dict()
        }), 201


@bp.route('/<int:match_id>', methods=['GET'])
@jwt_required()
def get_match(match_id):
    """获取对战详情"""
    match = PKMatch.query.get(match_id)
    
    if not match:
        return jsonify({'error': 'Match not found'}), 404
    
    return jsonify({'match': match.to_dict()})


@bp.route('/<int:match_id>/words', methods=['GET'])
@jwt_required()
def get_match_words(match_id):
    """获取对战单词"""
    match = PKMatch.query.get(match_id)
    
    if not match:
        return jsonify({'error': 'Match not found'}), 404
    
    # 随机选择单词
    words = Word.query.order_by(func.random()).limit(match.word_count).all()
    
    return jsonify({
        'words': [word.to_dict(include_examples=True) for word in words]
    })


@bp.route('/<int:match_id>/submit', methods=['POST'])
@jwt_required()
def submit_answer(match_id):
    """提交答案"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    match = PKMatch.query.get(match_id)
    if not match:
        return jsonify({'error': 'Match not found'}), 404
    
    if match.status != 'ongoing':
        return jsonify({'error': 'Match is not ongoing'}), 400
    
    word_id = data.get('word_id')
    is_correct = data.get('is_correct', False)
    time_spent = data.get('time_spent', 0)
    user_answer = data.get('user_answer')
    
    # 创建答题记录
    record = PKRecord(
        match_id=match_id,
        user_id=user_id,
        word_id=word_id,
        is_correct=is_correct,
        time_spent=time_spent,
        user_answer=user_answer
    )
    
    db.session.add(record)
    db.session.commit()
    
    return jsonify({
        'message': 'Answer submitted successfully',
        'record': record.to_dict()
    })


@bp.route('/<int:match_id>/finish', methods=['POST'])
@jwt_required()
def finish_match(match_id):
    """结束对战"""
    user_id = int(get_jwt_identity())
    
    match = PKMatch.query.get(match_id)
    if not match:
        return jsonify({'error': 'Match not found'}), 404
    
    if match.status != 'ongoing':
        return jsonify({'error': 'Match is not ongoing'}), 400
    
    # 计算双方得分
    challenger_records = PKRecord.query.filter_by(
        match_id=match_id,
        user_id=match.challenger_id
    ).all()
    
    opponent_records = PKRecord.query.filter_by(
        match_id=match_id,
        user_id=match.opponent_id
    ).all()
    
    challenger_score = sum(1 for r in challenger_records if r.is_correct)
    opponent_score = sum(1 for r in opponent_records if r.is_correct)
    
    # 确定胜者
    if challenger_score > opponent_score:
        match.winner_id = match.challenger_id
        winner = User.query.get(match.challenger_id)
        winner.total_pk_wins += 1
    elif opponent_score > challenger_score:
        match.winner_id = match.opponent_id
        winner = User.query.get(match.opponent_id)
        winner.total_pk_wins += 1
    # 平局不设置winner_id
    
    match.status = 'finished'
    match.finished_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Match finished',
        'match': match.to_dict(),
        'challenger_score': challenger_score,
        'opponent_score': opponent_score
    })


@bp.route('/history', methods=['GET'])
@jwt_required()
def get_match_history():
    """获取对战历史"""
    user_id = int(get_jwt_identity())
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    from sqlalchemy import or_
    pagination = PKMatch.query.filter(
        or_(
            PKMatch.challenger_id == user_id,
            PKMatch.opponent_id == user_id
        ),
        PKMatch.status == 'finished'
    ).order_by(PKMatch.finished_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    matches = [match.to_dict() for match in pagination.items]
    
    return jsonify({
        'matches': matches,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@bp.route('/leaderboard', methods=['GET'])
@jwt_required()
def get_leaderboard():
    """获取排行榜"""
    limit = request.args.get('limit', 10, type=int)
    
    users = User.query.order_by(User.total_pk_wins.desc()).limit(limit).all()
    
    leaderboard = []
    for rank, user in enumerate(users, 1):
        leaderboard.append({
            'rank': rank,
            'user_id': user.id,
            'username': user.username,
            'nickname': user.nickname,
            'avatar': user.avatar,
            'total_wins': user.total_pk_wins
        })
    
    return jsonify({'leaderboard': leaderboard})

