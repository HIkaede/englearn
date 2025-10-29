from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.forum import Post, Comment
from datetime import datetime

bp = Blueprint('forum', __name__)


@bp.route('/posts', methods=['GET'])
@jwt_required()
def get_posts():
    """获取帖子列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    category = request.args.get('category')
    
    query = Post.query
    
    if category:
        query = query.filter_by(category=category)
    
    # 置顶帖子排在前面
    pagination = query.order_by(
        Post.is_pinned.desc(),
        Post.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    posts = [post.to_dict(include_author=True) for post in pagination.items]
    
    return jsonify({
        'posts': posts,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    })


@bp.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    """创建帖子"""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data.get('title') or not data.get('content'):
        return jsonify({'error': 'Title and content are required'}), 400
    
    post = Post(
        user_id=user_id,
        title=data['title'],
        content=data['content'],
        category=data.get('category', 'discussion')
    )
    
    db.session.add(post)
    db.session.commit()
    
    return jsonify({
        'message': 'Post created successfully',
        'post': post.to_dict(include_author=True)
    }), 201


@bp.route('/posts/<int:post_id>', methods=['GET'])
@jwt_required()
def get_post(post_id):
    """获取帖子详情"""
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    # 增加浏览量
    post.view_count += 1
    db.session.commit()
    
    return jsonify({
        'post': post.to_dict(include_author=True, include_comments=True)
    })


@bp.route('/posts/<int:post_id>', methods=['PUT'])
@jwt_required()
def update_post(post_id):
    """更新帖子"""
    user_id = int(get_jwt_identity())
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    if post.user_id != user_id:
        return jsonify({'error': 'Permission denied'}), 403
    
    data = request.get_json()
    
    if 'title' in data:
        post.title = data['title']
    if 'content' in data:
        post.content = data['content']
    if 'category' in data:
        post.category = data['category']
    
    post.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Post updated successfully',
        'post': post.to_dict(include_author=True)
    })


@bp.route('/posts/<int:post_id>', methods=['DELETE'])
@jwt_required()
def delete_post(post_id):
    """删除帖子"""
    user_id = int(get_jwt_identity())
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    if post.user_id != user_id:
        return jsonify({'error': 'Permission denied'}), 403
    
    db.session.delete(post)
    db.session.commit()
    
    return jsonify({'message': 'Post deleted successfully'})


@bp.route('/posts/<int:post_id>/like', methods=['POST'])
@jwt_required()
def like_post(post_id):
    """点赞帖子"""
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    post.like_count += 1
    db.session.commit()
    
    return jsonify({
        'message': 'Post liked successfully',
        'like_count': post.like_count
    })


@bp.route('/posts/<int:post_id>/comments', methods=['POST'])
@jwt_required()
def create_comment(post_id):
    """创建评论"""
    user_id = int(get_jwt_identity())
    post = Post.query.get(post_id)
    
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    
    if post.is_closed:
        return jsonify({'error': 'Post is closed for comments'}), 400
    
    data = request.get_json()
    
    if not data.get('content'):
        return jsonify({'error': 'Content is required'}), 400
    
    comment = Comment(
        post_id=post_id,
        user_id=user_id,
        content=data['content'],
        parent_id=data.get('parent_id')
    )
    
    db.session.add(comment)
    
    # 更新帖子评论数
    post.comment_count += 1
    
    db.session.commit()
    
    return jsonify({
        'message': 'Comment created successfully',
        'comment': comment.to_dict(include_author=True)
    }), 201


@bp.route('/comments/<int:comment_id>', methods=['PUT'])
@jwt_required()
def update_comment(comment_id):
    """更新评论"""
    user_id = int(get_jwt_identity())
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': 'Comment not found'}), 404
    
    if comment.user_id != user_id:
        return jsonify({'error': 'Permission denied'}), 403
    
    data = request.get_json()
    
    if 'content' in data:
        comment.content = data['content']
    
    comment.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Comment updated successfully',
        'comment': comment.to_dict(include_author=True)
    })


@bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(comment_id):
    """删除评论"""
    user_id = int(get_jwt_identity())
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': 'Comment not found'}), 404
    
    if comment.user_id != user_id:
        return jsonify({'error': 'Permission denied'}), 403
    
    post = Post.query.get(comment.post_id)
    if post:
        post.comment_count -= 1
    
    db.session.delete(comment)
    db.session.commit()
    
    return jsonify({'message': 'Comment deleted successfully'})


@bp.route('/comments/<int:comment_id>/like', methods=['POST'])
@jwt_required()
def like_comment(comment_id):
    """点赞评论"""
    comment = Comment.query.get(comment_id)
    
    if not comment:
        return jsonify({'error': 'Comment not found'}), 404
    
    comment.like_count += 1
    db.session.commit()
    
    return jsonify({
        'message': 'Comment liked successfully',
        'like_count': comment.like_count
    })

