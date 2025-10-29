from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User
from app.models.checkin import CheckIn
from datetime import datetime, date, timedelta
from sqlalchemy import func

bp = Blueprint('checkin', __name__)


@bp.route('/', methods=['POST'])
@jwt_required()
def checkin():
    """每日打卡"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    today = date.today()
    
    # 检查今天是否已打卡
    existing_checkin = CheckIn.query.filter_by(
        user_id=user_id,
        checkin_date=today
    ).first()
    
    if existing_checkin:
        return jsonify({'error': 'Already checked in today'}), 409
    
    data = request.get_json() or {}
    
    # 创建打卡记录
    checkin_record = CheckIn(
        user_id=user_id,
        checkin_date=today,
        words_learned=data.get('words_learned', 0),
        words_reviewed=data.get('words_reviewed', 0),
        study_duration=data.get('study_duration', 0),
        note=data.get('note')
    )
    
    db.session.add(checkin_record)
    
    # 更新用户连续打卡天数
    yesterday = today - timedelta(days=1)
    yesterday_checkin = CheckIn.query.filter_by(
        user_id=user_id,
        checkin_date=yesterday
    ).first()
    
    if yesterday_checkin:
        user.continuous_days += 1
    else:
        user.continuous_days = 1
    
    user.total_days_checkin += 1
    
    db.session.commit()
    
    return jsonify({
        'message': 'Check-in successful',
        'checkin': checkin_record.to_dict(),
        'continuous_days': user.continuous_days
    }), 201


@bp.route('/today', methods=['GET'])
@jwt_required()
def get_today_checkin():
    """获取今日打卡状态"""
    user_id = int(get_jwt_identity())
    today = date.today()
    
    checkin_record = CheckIn.query.filter_by(
        user_id=user_id,
        checkin_date=today
    ).first()
    
    if not checkin_record:
        return jsonify({
            'checked_in': False,
            'message': 'Not checked in today'
        })
    
    return jsonify({
        'checked_in': True,
        'checkin': checkin_record.to_dict()
    })


@bp.route('/history', methods=['GET'])
@jwt_required()
def get_checkin_history():
    """获取打卡历史"""
    user_id = int(get_jwt_identity())
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 30, type=int)
    
    pagination = CheckIn.query.filter_by(user_id=user_id)\
        .order_by(CheckIn.checkin_date.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
    
    checkins = [checkin.to_dict() for checkin in pagination.items]
    
    return jsonify({
        'checkins': checkins,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@bp.route('/stats', methods=['GET'])
@jwt_required()
def get_checkin_stats():
    """获取打卡统计"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # 本月打卡天数
    today = date.today()
    first_day_of_month = date(today.year, today.month, 1)
    
    month_checkins = CheckIn.query.filter(
        CheckIn.user_id == user_id,
        CheckIn.checkin_date >= first_day_of_month
    ).count()
    
    # 总学习时长
    total_duration = db.session.query(func.sum(CheckIn.study_duration))\
        .filter(CheckIn.user_id == user_id)\
        .scalar() or 0
    
    # 总学习单词数
    total_words = db.session.query(func.sum(CheckIn.words_learned))\
        .filter(CheckIn.user_id == user_id)\
        .scalar() or 0
    
    # 总复习单词数
    total_reviews = db.session.query(func.sum(CheckIn.words_reviewed))\
        .filter(CheckIn.user_id == user_id)\
        .scalar() or 0
    
    return jsonify({
        'total_days': user.total_days_checkin,
        'continuous_days': user.continuous_days,
        'month_checkins': month_checkins,
        'total_duration': total_duration,
        'total_words': total_words,
        'total_reviews': total_reviews
    })


@bp.route('/calendar/<int:year>/<int:month>', methods=['GET'])
@jwt_required()
def get_checkin_calendar(year, month):
    """获取指定月份的打卡日历"""
    user_id = int(get_jwt_identity())
    
    # 获取指定月份的所有打卡记录
    first_day = date(year, month, 1)
    if month == 12:
        last_day = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(year, month + 1, 1) - timedelta(days=1)
    
    checkins = CheckIn.query.filter(
        CheckIn.user_id == user_id,
        CheckIn.checkin_date >= first_day,
        CheckIn.checkin_date <= last_day
    ).all()
    
    # 转换为日期字典
    calendar_data = {
        checkin.checkin_date.isoformat(): checkin.to_dict()
        for checkin in checkins
    }
    
    return jsonify({
        'year': year,
        'month': month,
        'calendar': calendar_data,
        'total_days': len(checkins)
    })

