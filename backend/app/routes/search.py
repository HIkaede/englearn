from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.models.word import Word

bp = Blueprint('search', __name__)


@bp.route('/words', methods=['GET'])
@jwt_required()
def search_words():
    """搜索单词"""
    query_str = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if not query_str:
        return jsonify({'error': 'Query string is required'}), 400
    
    # 搜索单词或定义
    query = Word.query.filter(
        (Word.word.like(f'%{query_str}%')) |
        (Word.definition.like(f'%{query_str}%'))
    )
    
    pagination = query.order_by(Word.frequency.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    words = [word.to_dict(include_examples=True) for word in pagination.items]
    
    return jsonify({
        'words': words,
        'query': query_str,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@bp.route('/words/<string:word>', methods=['GET'])
@jwt_required()
def quick_search(word):
    """快速查词"""
    word_obj = Word.query.filter_by(word=word.lower()).first()
    
    if not word_obj:
        # 模糊匹配
        similar_words = Word.query.filter(
            Word.word.like(f'%{word.lower()}%')
        ).limit(5).all()
        
        return jsonify({
            'found': False,
            'message': 'Word not found',
            'suggestions': [w.to_dict() for w in similar_words]
        }), 404
    
    return jsonify({
        'found': True,
        'word': word_obj.to_dict(include_examples=True)
    })

