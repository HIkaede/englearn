from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.word import Word
from app.models.learning import LearningRecord, ReviewSchedule
from app.services.ebbinghaus import EbbinghausService
from datetime import datetime
from sqlalchemy import func

bp = Blueprint('learning', __name__)


@bp.route('/today', methods=['GET'])
@jwt_required()
def get_today_words():
    """获取今日学习任务"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 获取用户已学习的单词ID
        learned_word_ids = [record.word_id for record in 
                            LearningRecord.query.filter_by(user_id=user_id).all()]
        
        # 获取新单词（用户还未学习的）
        if learned_word_ids:
            new_words = Word.query.filter(~Word.id.in_(learned_word_ids)).limit(user.daily_word_target).all()
        else:
            new_words = Word.query.limit(user.daily_word_target).all()
        
        # 获取今日需要复习的单词
        today = datetime.utcnow().date()
        review_schedules = ReviewSchedule.query.filter(
            ReviewSchedule.user_id == user_id,
            ReviewSchedule.completed == False,
            func.date(ReviewSchedule.scheduled_at) <= today
        ).all()
        
        return jsonify({
            'new_words': [word.to_dict(include_examples=True) for word in new_words],
            'review_words': [schedule.to_dict(include_word=True) for schedule in review_schedules],
            'total_new': len(new_words),
            'total_review': len(review_schedules)
        })
    except Exception as e:
        print(f"Error in get_today_words: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 422


@bp.route('/learn', methods=['POST'])
@jwt_required()
def learn_word():
    """学习新单词"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    word_id = data.get('word_id')
    if not word_id:
        return jsonify({'error': 'Word ID is required'}), 400
    
    word = Word.query.get(word_id)
    if not word:
        return jsonify({'error': 'Word not found'}), 404
    
    # 检查是否已学习
    existing_record = LearningRecord.query.filter_by(
        user_id=user_id,
        word_id=word_id
    ).first()
    
    if existing_record:
        return jsonify({'error': 'Word already learned'}), 409
    
    # 创建学习记录
    record = LearningRecord(
        user_id=user_id,
        word_id=word_id,
        status='learning',
        mastery_level=1
    )
    
    # 设置首次复习时间（第二天）
    next_review = EbbinghausService.get_next_review_date(0)
    record.next_review_at = next_review
    
    db.session.add(record)
    
    # 创建第一个复习计划
    schedule = ReviewSchedule(
        user_id=user_id,
        word_id=word_id,
        review_stage=0,
        scheduled_at=next_review
    )
    db.session.add(schedule)
    
    # 更新用户统计
    user = User.query.get(user_id)
    user.total_words_learned += 1
    
    db.session.commit()
    
    return jsonify({
        'message': 'Word learned successfully',
        'record': record.to_dict(include_word=True)
    }), 201


@bp.route('/records', methods=['GET'])
@jwt_required()
def get_learning_records():
    """获取学习记录"""
    user_id = int(get_jwt_identity())
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    
    query = LearningRecord.query.filter_by(user_id=user_id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(LearningRecord.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    records = [record.to_dict(include_word=True) for record in pagination.items]
    
    return jsonify({
        'records': records,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_learning_stats():
    """获取学习统计"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # 统计各状态的单词数量
        total_learning = LearningRecord.query.filter_by(
            user_id=user_id, status='learning'
        ).count()
        
        total_reviewing = LearningRecord.query.filter_by(
            user_id=user_id, status='reviewing'
        ).count()
        
        total_mastered = LearningRecord.query.filter_by(
            user_id=user_id, status='mastered'
        ).count()
        
        # 今日学习统计
        today = datetime.utcnow().date()
        today_learned = LearningRecord.query.filter(
            LearningRecord.user_id == user_id,
            func.date(LearningRecord.first_learned_at) == today
        ).count()
        
        # 待复习数量
        pending_review = ReviewSchedule.query.filter(
            ReviewSchedule.user_id == user_id,
            ReviewSchedule.completed == False,
            func.date(ReviewSchedule.scheduled_at) <= today
        ).count()
        
        return jsonify({
            'total_words_learned': user.total_words_learned,
            'total_learning': total_learning,
            'total_reviewing': total_reviewing,
            'total_mastered': total_mastered,
            'today_learned': today_learned,
            'pending_review': pending_review,
            'daily_target': user.daily_word_target,
            'continuous_days': user.continuous_days
        })
    except Exception as e:
        print(f"Error in get_learning_stats: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 422

