import axios from './axios'

export const forumAPI = {
  // 获取帖子列表
  getPosts(params) {
    return axios.get('/forum/posts', { params })
  },
  
  // 创建帖子
  createPost(data) {
    return axios.post('/forum/posts', data)
  },
  
  // 获取帖子详情
  getPost(postId) {
    return axios.get(`/forum/posts/${postId}`)
  },
  
  // 更新帖子
  updatePost(postId, data) {
    return axios.put(`/forum/posts/${postId}`, data)
  },
  
  // 删除帖子
  deletePost(postId) {
    return axios.delete(`/forum/posts/${postId}`)
  },
  
  // 点赞帖子
  likePost(postId) {
    return axios.post(`/forum/posts/${postId}/like`)
  },
  
  // 创建评论
  createComment(postId, data) {
    return axios.post(`/forum/posts/${postId}/comments`, data)
  },
  
  // 更新评论
  updateComment(commentId, data) {
    return axios.put(`/forum/comments/${commentId}`, data)
  },
  
  // 删除评论
  deleteComment(commentId) {
    return axios.delete(`/forum/comments/${commentId}`)
  },
  
  // 点赞评论
  likeComment(commentId) {
    return axios.post(`/forum/comments/${commentId}/like`)
  }
}

