<template>
  <div class="forum-post-page">
    <section class="post-hero">
      <div class="hero-layer hero-layer--glow"></div>
      <div class="hero-layer hero-layer--flare"></div>
      <div class="hero-body">
        <div class="hero-intro">
          <p class="hero-eyebrow">EngLearn 社区</p>
          <h1 class="hero-title">{{ heroTitle }}</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
          <div class="hero-tags">
            <span class="hero-tag">
              <el-icon><ChatDotRound /></el-icon>
              {{ postCategoryLabel }}
            </span>
            <span v-if="heroAuthorLabel" class="hero-tag hero-tag--alt">
              <el-icon><User /></el-icon>
              {{ heroAuthorLabel }}
            </span>
          </div>
        </div>
        <div class="hero-stats">
          <div v-for="item in heroStats" :key="item.label" class="hero-stat">
            <div class="stat-icon" :style="{ background: item.tint }">
              <el-icon :style="{ color: item.color }">
                <component :is="item.icon" />
              </el-icon>
            </div>
            <div class="stat-meta">
              <span class="stat-value">{{ item.value }}</span>
              <span class="stat-label">{{ item.label }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <main class="post-main">
      <div class="post-layout">
        <div class="post-column">
          <el-card class="post-card">
            <div v-if="loading" class="state state--loading">
              <el-icon class="state-icon is-loading" :size="56"><Loading /></el-icon>
              <p>正在加载帖子内容…</p>
            </div>
            <el-empty v-else-if="!post" description="未找到对应帖子" />
            <template v-else>
              <div class="post-header">
                <div class="author-info">
                  <el-avatar :src="post.author.avatar" :size="48">
                    {{ post.author.nickname?.[0] || 'U' }}
                  </el-avatar>
                  <div class="author-meta">
                    <span class="author-name">{{ post.author.nickname }}</span>
                    <span class="author-time">{{ formatRelativeTime(post.created_at) }}</span>
                  </div>
                </div>
                <el-tag :type="postCategoryType" effect="light" round>{{ postCategoryLabel }}</el-tag>
              </div>

              <div class="post-body">
                <h2 class="post-title">{{ post.title }}</h2>
                <div class="post-content">{{ post.content }}</div>
              </div>

              <div class="post-footer">
                <div class="post-stats">
                  <span><el-icon><View /></el-icon>{{ post.view_count }}</span>
                  <span><el-icon><ChatDotRound /></el-icon>{{ post.comment_count }}</span>
                </div>
                <el-button :type="liked ? 'primary' : 'default'" round @click="likePost">
                  <el-icon><Like /></el-icon>
                  点赞 {{ post.like_count }}
                </el-button>
              </div>
            </template>
          </el-card>

          <el-card class="comments-card">
            <template #header>
              <div class="comments-header">
                <h3>全部评论</h3>
                <span class="comment-count">{{ post?.comment_count || 0 }} 条互动</span>
              </div>
            </template>

            <div v-if="post" class="comment-editor">
              <el-input
                v-model="commentContent"
                type="textarea"
                :rows="3"
                maxlength="500"
                show-word-limit
                placeholder="分享你的观点或建议…"
              />
              <div class="comment-actions">
                <el-button type="primary" round :loading="commenting" @click="submitComment">发表评论</el-button>
              </div>
            </div>

            <div class="comments-list">
              <template v-if="loading">
                <div class="comment-skeleton" v-for="index in 2" :key="index"></div>
              </template>
              <template v-else-if="post && post.comments.length">
                <div v-for="comment in post.comments" :key="comment.id" class="comment-item">
                  <el-avatar :src="comment.author.avatar" :size="40">
                    {{ comment.author.nickname?.[0] || 'U' }}
                  </el-avatar>
                  <div class="comment-meta">
                    <div class="comment-header">
                      <span class="comment-author">{{ comment.author.nickname }}</span>
                      <span class="comment-time">{{ formatRelativeTime(comment.created_at) }}</span>
                    </div>
                    <p class="comment-text">{{ comment.content }}</p>
                    <div class="comment-footer">
                      <el-button text @click="likeComment(comment.id)">
                        <el-icon><Like /></el-icon>
                        {{ comment.like_count }}
                      </el-button>
                    </div>
                  </div>
                </div>
              </template>
              <el-empty v-else description="暂时还没有评论，快来抢沙发！" />
            </div>
          </el-card>
        </div>

        <aside class="post-sidebar">
          <el-card class="sidebar-card outline-card">
            <div class="side-header">
              <h3>帖子概览</h3>
              <span class="side-sub">快速掌握重点信息</span>
            </div>
            <ul class="outline-list">
              <li>
                <span class="label">作者</span>
                <span class="value">{{ post?.author.nickname || '—' }}</span>
              </li>
              <li>
                <span class="label">发布于</span>
                <span class="value">{{ post ? formatAbsoluteDate(post.created_at) : '—' }}</span>
              </li>
              <li>
                <span class="label">分类</span>
                <span class="value">{{ postCategoryLabel }}</span>
              </li>
            </ul>
          </el-card>

          <el-card class="sidebar-card tips-card">
            <div class="side-header">
              <h3>互动建议</h3>
              <span class="side-sub">营造高效讨论</span>
            </div>
            <ul class="tips-list">
              <li v-for="tip in interactionTips" :key="tip">{{ tip }}</li>
            </ul>
          </el-card>
        </aside>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { forumAPI } from '@/api/forum'
import { ElMessage } from 'element-plus'
import { ChatDotRound, View, Like, Loading, User } from '@element-plus/icons-vue'

const route = useRoute()

const post = ref(null)
const loading = ref(true)
const liked = ref(false)
const commentContent = ref('')
const commenting = ref(false)

const categoryLabels = {
  discussion: '讨论',
  question: '问题',
  share: '分享',
  other: '其他'
}

const categoryTypes = {
  discussion: '',
  question: 'warning',
  share: 'success',
  other: 'info'
}

const postCategoryLabel = computed(() => {
  if (!post.value) return '社区话题'
  return categoryLabels[post.value.category] || post.value.category
})

const postCategoryType = computed(() => {
  if (!post.value) return ''
  return categoryTypes[post.value.category] || ''
})

const heroTitle = computed(() => {
  if (loading.value) return '正在加载帖子内容'
  if (!post.value) return '未找到对应帖子'
  return post.value.title
})

const heroAuthorLabel = computed(() => {
  if (!post.value) return ''
  return `作者 ${post.value.author.nickname}`
})

const heroSubtitle = computed(() => {
  if (loading.value) return '稍候片刻，精彩讨论即将呈现。'
  if (!post.value) return '可能已被删除或链接失效，请返回讨论区查看其他话题。'
  return `发布于 ${formatRelativeTime(post.value.created_at)} · 一起探讨更多学习灵感。`
})

const heroStats = computed(() => {
  const stats = post.value
  return [
    {
      label: '浏览次数',
      value: stats ? stats.view_count : '—',
      icon: View,
      color: '#6366f1',
      tint: 'rgba(99, 102, 241, 0.16)'
    },
    {
      label: '评论数',
      value: stats ? stats.comment_count : '—',
      icon: ChatDotRound,
      color: '#22c55e',
      tint: 'rgba(34, 197, 94, 0.16)'
    },
    {
      label: '点赞数',
      value: stats ? stats.like_count : '—',
      icon: Like,
      color: '#f97316',
      tint: 'rgba(249, 115, 22, 0.16)'
    }
  ]
})

const interactionTips = computed(() => {
  if (!post.value) {
    return ['加载完成后即可查看互动建议。']
  }
  return [
    '围绕主题分享观点，引用例子让讨论更有说服力。',
    '善用“回复”功能与他人互动，保持礼貌与尊重。',
    '点赞优质回复，让更多学习者看到有价值的观点。'
  ]
})

const loadPost = async () => {
  loading.value = true
  try {
    const response = await forumAPI.getPost(route.params.id)
    post.value = response.post
  } catch (error) {
    ElMessage.error('加载失败')
    post.value = null
  } finally {
    loading.value = false
  }
}

const likePost = async () => {
  if (liked.value || !post.value) return

  try {
    await forumAPI.likePost(post.value.id)
    post.value.like_count += 1
    liked.value = true
  } catch (error) {
    console.error('Like post failed:', error)
  }
}

const likeComment = async (commentId) => {
  if (!post.value) return

  try {
    await forumAPI.likeComment(commentId)
    const comment = post.value.comments.find((c) => c.id === commentId)
    if (comment) {
      comment.like_count += 1
    }
  } catch (error) {
    console.error('Like comment failed:', error)
  }
}

const submitComment = async () => {
  if (!post.value) return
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

function formatRelativeTime(timeStr) {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now.getTime() - date.getTime()

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 2592000000) return `${Math.floor(diff / 86400000)} 天前`

  return date.toLocaleDateString('zh-CN')
}

function formatAbsoluteDate(timeStr) {
  if (!timeStr) return '—'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  loadPost()
})
</script>

<style scoped>
.forum-post-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(99, 102, 241, 0.1), rgba(79, 70, 229, 0.08));
  display: flex;
  flex-direction: column;
  gap: 36px;
}

.post-hero {
  position: relative;
  padding: 48px 0;
  overflow: hidden;
}

.hero-layer {
  position: absolute;
  inset: 0;
}

.hero-layer--glow {
  background: linear-gradient(120deg, rgba(99, 102, 241, 0.2), rgba(129, 140, 248, 0.18));
}

.hero-layer--flare {
  background: radial-gradient(circle at 22% 30%, rgba(147, 197, 253, 0.28), transparent 60%);
  mix-blend-mode: screen;
}

.hero-body {
  position: relative;
  z-index: 1;
  width: min(100%, calc(var(--content-max-width) + 120px));
  margin: 0 auto;
  padding: 0 clamp(20px, 5vw, 40px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 48px;
}

.hero-intro {
  display: flex;
  flex-direction: column;
  gap: 18px;
  max-width: 540px;
}

.hero-eyebrow {
  letter-spacing: 2px;
  font-size: 13px;
  font-weight: 600;
  color: #4f46e5;
  text-transform: uppercase;
}

.hero-title {
  margin: 0;
  font-size: clamp(34px, 4vw, 46px);
  color: #0f172a;
}

.hero-subtitle {
  margin: 0;
  font-size: 16px;
  color: #475569;
  line-height: 1.6;
}

.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hero-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.92);
  color: #4338ca;
  font-size: 13px;
  font-weight: 600;
  box-shadow: 0 20px 36px rgba(67, 56, 202, 0.18);
}

.hero-tag--alt {
  background: rgba(34, 197, 94, 0.12);
  color: #047857;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px 32px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 24px 48px rgba(59, 130, 246, 0.16);
}

.hero-stat {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  width: 52px;
  height: 52px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon .el-icon {
  font-size: 26px;
}

.stat-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: #0f172a;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
}

.post-main {
  padding: 0 clamp(20px, 5vw, 40px) 56px;
}

.post-layout {
  width: min(100%, var(--content-max-width));
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(0, 0.8fr);
  gap: 28px;
  align-items: start;
}

.post-column {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.post-card,
.comments-card,
.sidebar-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.95);
  box-shadow: 0 24px 44px rgba(99, 102, 241, 0.14);
}

.post-card {
  padding: 28px 32px;
  min-height: 320px;
}

.state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 14px;
  color: #64748b;
  height: 260px;
}

.state-icon {
  color: #4f46e5;
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.author-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.author-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.author-name {
  font-size: 16px;
  font-weight: 600;
  color: #0f172a;
}

.author-time {
  font-size: 13px;
  color: #94a3b8;
}

.post-body {
  margin-top: 24px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.post-title {
  margin: 0;
  font-size: clamp(24px, 3vw, 32px);
  color: #0f172a;
}

.post-content {
  font-size: 16px;
  line-height: 1.8;
  color: #334155;
  white-space: pre-wrap;
}

.post-footer {
  margin-top: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 18px;
}

.post-stats {
  display: flex;
  gap: 18px;
  color: #64748b;
}

.post-stats span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.comments-card {
  padding: 26px 30px;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.comments-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.comments-header h3 {
  margin: 0;
  font-size: 20px;
  color: #0f172a;
}

.comment-count {
  font-size: 13px;
  color: #94a3b8;
}

.comment-editor {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-actions {
  display: flex;
  justify-content: flex-end;
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  border-radius: 18px;
  background: rgba(248, 250, 255, 0.92);
  box-shadow: inset 0 0 0 1px rgba(79, 70, 229, 0.08);
}

.comment-meta {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.comment-author {
  font-weight: 600;
  color: #0f172a;
}

.comment-time {
  font-size: 12px;
  color: #94a3b8;
}

.comment-text {
  margin: 0;
  color: #475569;
  line-height: 1.6;
}

.comment-footer {
  display: flex;
  justify-content: flex-end;
}

.comment-skeleton {
  height: 80px;
  border-radius: 18px;
  background: linear-gradient(110deg, rgba(226, 232, 240, 0.6) 25%, rgba(226, 232, 240, 0.9) 50%, rgba(226, 232, 240, 0.6) 75%);
  background-size: 200% 100%;
  animation: skeleton 1.6s ease infinite;
}

.post-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.sidebar-card {
  padding: 26px 28px;
}

.side-header {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.side-header h3 {
  margin: 0;
  font-size: 18px;
  color: #0f172a;
}

.side-sub {
  font-size: 13px;
  color: #94a3b8;
}

.outline-list {
  margin: 20px 0 0;
  padding: 0;
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.outline-list li {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  font-size: 14px;
  color: #475569;
}

.outline-list .label {
  color: #94a3b8;
}

.tips-list {
  margin: 18px 0 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #475569;
  font-size: 14px;
}

@keyframes skeleton {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .post-layout {
    grid-template-columns: 1fr;
  }

  .post-sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .sidebar-card {
    flex: 1 1 280px;
  }
}

@media (max-width: 768px) {
  .post-hero {
    padding: 38px 0;
  }

  .post-card,
  .comments-card {
    padding: 24px;
  }

  .comment-item {
    flex-direction: column;
  }
}

@media (max-width: 560px) {
  .hero-tag {
    width: 100%;
    justify-content: center;
  }

  .post-stats {
    flex-direction: column;
    align-items: flex-start;
  }

  .comment-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .post-sidebar {
    flex-direction: column;
  }
}
</style>

