<template>
  <div class="post-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div v-if="post" class="post-content">
      <el-card class="post-card">
        <div class="post-header">
          <div class="post-meta">
            <el-tag :type="getCategoryType(post.category)">
              {{ getCategoryLabel(post.category) }}
            </el-tag>
            <h1>{{ post.title }}</h1>
          </div>
          
          <div class="author-info">
            <el-avatar :src="post.author.avatar" :size="40">
              {{ post.author.nickname?.[0] || 'U' }}
            </el-avatar>
            <div class="author-details">
              <div class="author-name">{{ post.author.nickname }}</div>
              <div class="post-time">{{ formatTime(post.created_at) }}</div>
            </div>
          </div>
        </div>

        <div class="post-body">
          <div class="content">{{ post.content }}</div>
        </div>

        <div class="post-footer">
          <div class="stats">
            <span><el-icon><View /></el-icon> {{ post.view_count }}</span>
            <span><el-icon><ChatDotRound /></el-icon> {{ post.comment_count }}</span>
          </div>
          <el-button @click="likePost" :type="liked ? 'primary' : ''">
            <el-icon><Like /></el-icon>
            {{ post.like_count }}
          </el-button>
        </div>
      </el-card>

      <!-- 评论区 -->
      <el-card class="comments-card">
        <template #header>
          <span>评论 ({{ post.comment_count }})</span>
        </template>

        <!-- 发表评论 -->
        <div class="comment-input">
          <el-input
            v-model="commentContent"
            type="textarea"
            :rows="3"
            placeholder="发表你的看法..."
          ></el-input>
          <el-button type="primary" @click="submitComment" :loading="commenting" style="margin-top: 10px">
            发表评论
          </el-button>
        </div>

        <!-- 评论列表 -->
        <div class="comments-list">
          <div v-for="comment in post.comments" :key="comment.id" class="comment-item">
            <el-avatar :src="comment.author.avatar" :size="36">
              {{ comment.author.nickname?.[0] || 'U' }}
            </el-avatar>
            <div class="comment-content">
              <div class="comment-author">{{ comment.author.nickname }}</div>
              <div class="comment-text">{{ comment.content }}</div>
              <div class="comment-footer">
                <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
                <el-button text @click="likeComment(comment.id)">
                  <el-icon><Like /></el-icon>
                  {{ comment.like_count }}
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { forumAPI } from '@/api/forum'
import { ElMessage } from 'element-plus'

const route = useRoute()

const post = ref(null)
const liked = ref(false)
const commentContent = ref('')
const commenting = ref(false)

const loadPost = async () => {
  try {
    const response = await forumAPI.getPost(route.params.id)
    post.value = response.post
  } catch (error) {
    ElMessage.error('加载失败')
  }
}

const likePost = async () => {
  if (liked.value) return
  
  try {
    await forumAPI.likePost(post.value.id)
    post.value.like_count++
    liked.value = true
  } catch (error) {
    console.error('Like post failed:', error)
  }
}

const likeComment = async (commentId) => {
  try {
    await forumAPI.likeComment(commentId)
    const comment = post.value.comments.find(c => c.id === commentId)
    if (comment) {
      comment.like_count++
    }
  } catch (error) {
    console.error('Like comment failed:', error)
  }
}

const submitComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  
  commenting.value = true
  try {
    await forumAPI.createComment(post.value.id, {
      content: commentContent.value
    })
    ElMessage.success('评论成功')
    commentContent.value = ''
    await loadPost()
  } catch (error) {
    console.error('Comment failed:', error)
  } finally {
    commenting.value = false
  }
}

const getCategoryType = (category) => {
  const types = {
    discussion: '',
    question: 'warning',
    share: 'success',
    other: 'info'
  }
  return types[category] || ''
}

const getCategoryLabel = (category) => {
  const labels = {
    discussion: '讨论',
    question: '问题',
    share: '分享',
    other: '其他'
  }
  return labels[category] || category
}

const formatTime = (timeStr) => {
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  if (diff < 2592000000) return `${Math.floor(diff / 86400000)}天前`
  
  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  loadPost()
})
</script>

<style scoped>
.post-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 20px;
}

.back-btn {
  margin-bottom: 20px;
}

.post-content {
  max-width: 900px;
  margin: 0 auto;
}

.post-card {
  margin-bottom: 20px;
}

.post-header {
  display: flex;
  justify-content: space-between;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.post-meta h1 {
  margin: 15px 0 0;
  color: #333;
  font-size: 24px;
}

.author-info {
  display: flex;
  gap: 12px;
}

.author-details {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.author-name {
  font-weight: 500;
  color: #333;
}

.post-time {
  font-size: 12px;
  color: #999;
}

.post-body {
  padding: 30px 0;
}

.content {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
  white-space: pre-wrap;
}

.post-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20px;
  border-top: 1px solid #eee;
}

.stats {
  display: flex;
  gap: 20px;
  color: #666;
}

.stats span {
  display: flex;
  align-items: center;
  gap: 5px;
}

.comments-card {
  margin-bottom: 20px;
}

.comment-input {
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
  margin-bottom: 20px;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-item {
  display: flex;
  gap: 12px;
}

.comment-content {
  flex: 1;
}

.comment-author {
  font-weight: 500;
  color: #333;
  margin-bottom: 8px;
}

.comment-text {
  color: #666;
  line-height: 1.6;
  margin-bottom: 8px;
}

.comment-footer {
  display: flex;
  align-items: center;
  gap: 15px;
}

.comment-time {
  font-size: 12px;
  color: #999;
}
</style>

