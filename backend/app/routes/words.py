from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.word import Word, WordExample

bp = Blueprint('words', __name__)


@bp.route('/', methods=['GET'])
@jwt_required()
def get_words():
    """获取单词列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    difficulty = request.args.get('difficulty', type=int)
    
    query = Word.query
    
    # 按难度筛选
    if difficulty:
        query = query.filter_by(difficulty=difficulty)
    
    # 分页
    pagination = query.order_by(Word.frequency.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    words = [word.to_dict() for word in pagination.items]
    
    return jsonify({
        'words': words,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@bp.route('/<int:word_id>', methods=['GET'])
@jwt_required()
def get_word(word_id):
    """获取单词详情"""
    word = Word.query.get(word_id)
    
    if not word:
        return jsonify({'error': 'Word not found'}), 404
    
    return jsonify({'word': word.to_dict(include_examples=True)})


@bp.route('/', methods=['POST'])
@jwt_required()
def create_word():
    """创建新单词（管理员功能）"""
    data = request.get_json()
    
    if not data.get('word') or not data.get('definition'):
        return jsonify({'error': 'Word and definition are required'}), 400
    
    # 检查单词是否已存在
    if Word.query.filter_by(word=data['word']).first():
        return jsonify({'error': 'Word already exists'}), 409
    
    word = Word(
        word=data['word'],
        pronunciation_us=data.get('pronunciation_us'),
        pronunciation_uk=data.get('pronunciation_uk'),
        audio_url_us=data.get('audio_url_us'),
        audio_url_uk=data.get('audio_url_uk'),
        part_of_speech=data.get('part_of_speech'),
        definition=data['definition'],
        difficulty=data.get('difficulty', 5),
        frequency=data.get('frequency', 0)
    )
    
    db.session.add(word)
    db.session.flush()
    
    # 添加例句
    examples = data.get('examples', [])
    for example_data in examples:
        example = WordExample(
            word_id=word.id,
            sentence_en=example_data['sentence_en'],
            sentence_cn=example_data['sentence_cn'],
            source=example_data.get('source'),
            source_url=example_data.get('source_url')
        )
        db.session.add(example)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Word created successfully',
        'word': word.to_dict(include_examples=True)
    }), 201


@bp.route('/<int:word_id>', methods=['PUT'])
@jwt_required()
def update_word(word_id):
    """更新单词（管理员功能）"""
    word = Word.query.get(word_id)
    
    if not word:
        return jsonify({'error': 'Word not found'}), 404
    
    data = request.get_json()
    
    # 更新字段
    if 'pronunciation_us' in data:
        word.pronunciation_us = data['pronunciation_us']
    if 'pronunciation_uk' in data:
        word.pronunciation_uk = data['pronunciation_uk']
    if 'audio_url_us' in data:
        word.audio_url_us = data['audio_url_us']
    if 'audio_url_uk' in data:
        word.audio_url_uk = data['audio_url_uk']
    if 'part_of_speech' in data:
        word.part_of_speech = data['part_of_speech']
    if 'definition' in data:
        word.definition = data['definition']
    if 'difficulty' in data:
        word.difficulty = data['difficulty']
    if 'frequency' in data:
        word.frequency = data['frequency']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Word updated successfully',
        'word': word.to_dict(include_examples=True)
    })


@bp.route('/<int:word_id>', methods=['DELETE'])
@jwt_required()
def delete_word(word_id):
    """删除单词（管理员功能）"""
    word = Word.query.get(word_id)
    
    if not word:
        return jsonify({'error': 'Word not found'}), 404
    
    db.session.delete(word)
    db.session.commit()
    
    return jsonify({'message': 'Word deleted successfully'})


@bp.route('/<int:word_id>/examples', methods=['POST'])
@jwt_required()
def add_example(word_id):
    """为单词添加例句"""
    word = Word.query.get(word_id)
    
    if not word:
        return jsonify({'error': 'Word not found'}), 404
    
    data = request.get_json()
    
    if not data.get('sentence_en') or not data.get('sentence_cn'):
        return jsonify({'error': 'English and Chinese sentences are required'}), 400
    
    example = WordExample(
        word_id=word_id,
        sentence_en=data['sentence_en'],
        sentence_cn=data['sentence_cn'],
        source=data.get('source'),
        source_url=data.get('source_url')
    )
    
    db.session.add(example)
    db.session.commit()
    
    return jsonify({
        'message': 'Example added successfully',
        'example': example.to_dict()
    }), 201

