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
  background: linear-gradient(160deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.06));
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
}

.back-btn {
  align-self: flex-start;
  margin-bottom: 24px;
}

.post-content {
  width: min(100%, 960px);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.post-card,
.comments-card {
  border-radius: var(--card-radius);
  border: none;
  box-shadow: 0 22px 48px rgba(118, 75, 162, 0.12);
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(102, 126, 234, 0.12);
}

.post-meta h1 {
  margin: 16px 0 0;
  color: #1f2937;
  font-size: clamp(22px, 4vw, 30px);
}

.author-info {
  display: flex;
  gap: 14px;
}

.author-details {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6px;
}

.author-name {
  font-weight: 600;
  color: #1f2937;
}

.post-time {
  font-size: 13px;
  color: #94a3b8;
}

.post-body {
  padding: 32px 0;
}

.content {
  font-size: 16px;
  line-height: 1.8;
  color: #334155;
  white-space: pre-wrap;
}

.post-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding-top: 20px;
  border-top: 1px solid rgba(102, 126, 234, 0.12);
}

.stats {
  display: flex;
  gap: 20px;
  color: #64748b;
}

.stats span {
  display: flex;
  align-items: center;
  gap: 6px;
}

.comments-card {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-input {
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(102, 126, 234, 0.12);
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-item {
  display: flex;
  gap: 14px;
}

.comment-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.comment-author {
  font-weight: 600;
  color: #1f2937;
}

.comment-text {
  color: #475569;
  line-height: 1.6;
}

.comment-footer {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.comment-time {
  font-size: 12px;
  color: #94a3b8;
}

@media (max-width: 900px) {
  .post-container {
    padding: 24px 18px;
  }

  .post-body {
    padding: 28px 0;
  }
}

@media (max-width: 768px) {
  .post-header {
    flex-direction: column;
  }

  .post-footer {
    flex-direction: column;
    align-items: flex-start;
  }

  .stats {
    width: 100%;
    justify-content: space-between;
  }

  .comment-item {
    align-items: flex-start;
  }
}

@media (max-width: 480px) {
  .post-container {
    padding: 18px 14px;
  }

  .comment-item {
    flex-direction: column;
  }

  .comment-footer {
    gap: 12px;
  }
}
</style>

