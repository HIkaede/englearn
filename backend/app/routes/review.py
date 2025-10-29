from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.learning import LearningRecord, ReviewSchedule
from app.services.ebbinghaus import EbbinghausService
from datetime import datetime

bp = Blueprint('review', __name__)


@bp.route('/submit', methods=['POST'])
@jwt_required()
def submit_review():
    """提交复习结果"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    word_id = data.get('word_id')
    is_correct = data.get('is_correct', False)
    
    if not word_id:
        return jsonify({'error': 'Word ID is required'}), 400
    
    # 获取学习记录
    record = LearningRecord.query.filter_by(
        user_id=user_id,
        word_id=word_id
    ).first()
    
    if not record:
        return jsonify({'error': 'Learning record not found'}), 404
    
    # 更新学习记录
    record.review_count += 1
    record.last_reviewed_at = datetime.utcnow()
    
    if is_correct:
        record.correct_count += 1
    else:
        record.wrong_count += 1
    
    # 重新计算掌握程度
    record.mastery_level = EbbinghausService.calculate_mastery_level(
        record.correct_count,
        record.wrong_count,
        record.review_count
    )
    
    # 计算复习阶段
    review_stage = EbbinghausService.calculate_review_stage(
        record.review_count,
        record.correct_count,
        record.wrong_count
    )
    
    # 判断是否已掌握
    if EbbinghausService.should_mark_as_mastered(record.mastery_level, review_stage):
        record.status = 'mastered'
        record.next_review_at = None
    else:
        record.status = 'reviewing'
        # 计算下次复习时间
        next_review = EbbinghausService.get_next_review_date(review_stage)
        record.next_review_at = next_review
        
        # 创建新的复习计划
        if next_review:
            schedule = ReviewSchedule(
                user_id=user_id,
                word_id=word_id,
                review_stage=review_stage,
                scheduled_at=next_review
            )
            db.session.add(schedule)
    
    # 标记当前复习计划为已完成
    current_schedule = ReviewSchedule.query.filter_by(
        user_id=user_id,
        word_id=word_id,
        completed=False
    ).first()
    
    if current_schedule:
        current_schedule.completed = True
        current_schedule.completed_at = datetime.utcnow()
        current_schedule.result = 'correct' if is_correct else 'wrong'
    
    db.session.commit()
    
    return jsonify({
        'message': 'Review submitted successfully',
        'record': record.to_dict(include_word=True)
    })


@bp.route('/schedule', methods=['GET'])
@jwt_required()
def get_review_schedule():
    """获取复习计划"""
    user_id = int(get_jwt_identity())
    
    # 获取未完成的复习计划
    schedules = ReviewSchedule.query.filter_by(
        user_id=user_id,
        completed=False
    ).order_by(ReviewSchedule.scheduled_at).all()
    
    return jsonify({
        'schedules': [schedule.to_dict(include_word=True) for schedule in schedules],
        'total': len(schedules)
    })


@bp.route('/today', methods=['GET'])
@jwt_required()
def get_today_review():
    """获取今日复习任务"""
    user_id = int(get_jwt_identity())
    today = datetime.utcnow().date()
    
    # 获取今日及之前未完成的复习
    from sqlalchemy import func
    schedules = ReviewSchedule.query.filter(
        ReviewSchedule.user_id == user_id,
        ReviewSchedule.completed == False,
        func.date(ReviewSchedule.scheduled_at) <= today
    ).order_by(ReviewSchedule.scheduled_at).all()
    
    return jsonify({
        'schedules': [schedule.to_dict(include_word=True) for schedule in schedules],
        'total': len(schedules)
    })


@bp.route('/history', methods=['GET'])
@jwt_required()
def get_review_history():
    """获取复习历史"""
    user_id = int(get_jwt_identity())
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = ReviewSchedule.query.filter_by(
        user_id=user_id,
        completed=True
    ).order_by(ReviewSchedule.completed_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    schedules = [schedule.to_dict(include_word=True) for schedule in pagination.items]
    
    return jsonify({
        'schedules': schedules,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })

