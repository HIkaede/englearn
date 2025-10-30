<template>
  <div class="forum-page">
    <section class="forum-hero">
      <div class="hero-layer hero-layer--soft"></div>
      <div class="hero-layer hero-layer--glow"></div>
      <div class="hero-body">
        <div class="hero-intro">
          <p class="hero-eyebrow">EngLearn 社区</p>
          <h1 class="hero-title">讨论区</h1>
          <p class="hero-subtitle">{{ heroSubtitle }}</p>
          <div class="hero-actions">
            <el-button type="primary" round @click="showCreateDialog = true">
              <el-icon><Plus /></el-icon>
              发起讨论
            </el-button>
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

    <main class="forum-main">
      <div class="forum-layout">
        <el-card class="forum-card posts-card">
          <template #header>
            <div class="posts-header">
              <div class="header-meta">
                <h2>{{ activeCategoryLabel }}</h2>
                <p>与全球学习者实时交流，分享方法、灵感与疑惑。</p>
              </div>
              <el-tabs
                v-model="activeCategory"
                class="category-tabs"
              >
                <el-tab-pane
                  v-for="tab in categoryTabs"
                  :key="tab.value"
                  :label="tab.label"
                  :name="tab.value"
                />
              </el-tabs>
            </div>
          </template>

          <div class="table-wrapper" v-loading="loadingPosts">
            <el-table
              :data="posts"
              :border="false"
              size="large"
              style="width: 100%"
              @row-click="goToPost"
              empty-text="暂无帖子，快来发布第一条吧！"
            >
              <el-table-column label="标题" min-width="300">
                <template #default="{ row }">
                  <div class="post-title">
                    <el-tag v-if="row.is_pinned" type="danger" size="small">置顶</el-tag>
                    <el-tag :type="getCategoryType(row.category)" size="small">
                      {{ getCategoryLabel(row.category) }}
                    </el-tag>
                    <span class="title-text">{{ row.title }}</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column label="作者" width="140">
                <template #default="{ row }">
                  <div class="author-info">
                    <el-avatar :src="row.author.avatar" :size="28">
                      {{ row.author.nickname?.[0] || 'U' }}
                    </el-avatar>
                    <span>{{ row.author.nickname }}</span>
                  </div>
                </template>
              </el-table-column>
              <el-table-column prop="view_count" label="浏览" width="80" />
              <el-table-column prop="comment_count" label="回复" width="80" />
              <el-table-column prop="like_count" label="点赞" width="80" />
              <el-table-column label="发布时间" width="160">
                <template #default="{ row }">
                  {{ formatTime(row.created_at) }}
                </template>
              </el-table-column>
            </el-table>
          </div>

          <div class="forum-pagination">
            <el-pagination
              v-model:current-page="currentPage"
              :page-size="pageSize"
              :total="total"
              layout="prev, pager, next"
              @current-change="loadPosts"
            />
          </div>
        </el-card>

        <aside class="forum-sidebar">
          <el-card class="forum-card quick-card">
            <div class="side-header">
              <h3>最新动态</h3>
              <span class="side-sub">捕捉社区热度</span>
            </div>
            <div class="highlight">
              <p class="highlight-label">最近更新</p>
              <p class="highlight-title">{{ latestPostTitle }}</p>
              <p class="highlight-meta">每日刷新最新话题，参与讨论赢取更多点赞。</p>
            </div>
            <el-button class="quick-action" type="primary" text @click="showCreateDialog = true">
              立刻分享想法
              <el-icon class="quick-icon"><ChatLineRound /></el-icon>
            </el-button>
          </el-card>

          <el-card class="forum-card tip-card">
            <div class="side-header">
              <h3>参与指南</h3>
              <span class="side-sub">让讨论更高效</span>
            </div>
            <ul class="tip-list">
              <li v-for="tip in sidebarTips" :key="tip">{{ tip }}</li>
            </ul>
          </el-card>
        </aside>
      </div>
    </main>

    <el-dialog v-model="showCreateDialog" title="发表新帖" width="600px">
      <el-form :model="postForm" :rules="postRules" ref="postFormRef" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="postForm.title" placeholder="请输入标题" />
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="postForm.category" placeholder="请选择分类">
            <el-option label="讨论" value="discussion" />
            <el-option label="问题" value="question" />
            <el-option label="分享" value="share" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="postForm.content"
            type="textarea"
            :rows="8"
            placeholder="请输入内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="createPost">发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { forumAPI } from '@/api/forum'
import { ElMessage } from 'element-plus'
import { Plus, ChatLineRound, CollectionTag, TrendCharts } from '@element-plus/icons-vue'

const router = useRouter()

const categoryTabs = [
  { label: '全部', value: '' },
  { label: '讨论', value: 'discussion' },
  { label: '问题', value: 'question' },
  { label: '分享', value: 'share' },
  { label: '其他', value: 'other' }
]

const activeCategory = ref('')
const posts = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const loadingPosts = ref(false)

const showCreateDialog = ref(false)
const creating = ref(false)
const postFormRef = ref(null)
const postForm = reactive({
  title: '',
  category: 'discussion',
  content: ''
})

const postRules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }],
  content: [{ required: true, message: '请输入内容', trigger: 'blur' }]
}

const getCategoryLabel = (category) => {
  const labels = {
    discussion: '讨论',
    question: '问题',
    share: '分享',
    other: '其他'
  }
  if (category === '') return '全部帖子'
  return labels[category] || category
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

const activeCategoryLabel = computed(() => getCategoryLabel(activeCategory.value))
const latestPostTitle = computed(() => posts.value?.[0]?.title || '等待你的新帖子')

const heroStats = computed(() => [
  {
    label: '帖子总数',
    value: `${total.value || 0} 条`,
    icon: ChatLineRound,
    color: '#6366f1',
    tint: 'rgba(99, 102, 241, 0.16)'
  },
  {
    label: '当前分类',
    value: activeCategoryLabel.value,
    icon: CollectionTag,
    color: '#f97316',
    tint: 'rgba(249, 115, 22, 0.16)'
  },
  {
    label: '本页帖子',
    value: `${posts.value.length} 条`,
    icon: TrendCharts,
    color: '#10b981',
    tint: 'rgba(16, 185, 129, 0.16)'
  }
])

const heroSubtitle = computed(() => `当前查看「${activeCategoryLabel.value}」，每日热门话题持续刷新，欢迎分享与互动。`)

const sidebarTips = computed(() => [
  '标题精炼明确，方便其他学习者快速了解主题。',
  `当前分类：${activeCategoryLabel.value}，欢迎围绕这一话题分享观点。`,
  '积极点赞与回复，社区互动越多，灵感越丰富。'
])

const loadPosts = async () => {
  loadingPosts.value = true
  try {
    const response = await forumAPI.getPosts({
      page: currentPage.value,
      per_page: pageSize.value,
      category: activeCategory.value || undefined
    })
    posts.value = response.posts
    total.value = response.total
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loadingPosts.value = false
  }
}

watch(activeCategory, () => {
  currentPage.value = 1
  loadPosts()
})

const createPost = async () => {
  if (!postFormRef.value) return

  await postFormRef.value.validate(async (valid) => {
    if (!valid) return

    creating.value = true
    try {
      await forumAPI.createPost(postForm)
      ElMessage.success('发布成功')
      showCreateDialog.value = false
      postForm.title = ''
      postForm.content = ''
      postForm.category = 'discussion'
      currentPage.value = 1
      await loadPosts()
    } catch (error) {
      console.error('Create post failed:', error)
      ElMessage.error('发布失败，请稍后再试')
    } finally {
      creating.value = false
    }
  })
}

const goToPost = (row) => {
  router.push(`/forum/post/${row.id}`)
}

const formatTime = (timeStr) => {
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 2592000000) return `${Math.floor(diff / 86400000)} 天前`

  return date.toLocaleDateString('zh-CN')
}

onMounted(() => {
  loadPosts()
})
</script>

<style scoped>
.forum-page {
  min-height: 100vh;
  background: radial-gradient(circle at top right, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.06));
  display: flex;
  flex-direction: column;
  gap: 36px;
}

.forum-hero {
  position: relative;
  padding: 48px 0;
  overflow: hidden;
}

.hero-layer {
  position: absolute;
  inset: 0;
}

.hero-layer--soft {
  background: linear-gradient(120deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.15));
}

.hero-layer--glow {
  background: radial-gradient(circle at 20% 26%, rgba(56, 189, 248, 0.28), transparent 62%);
  mix-blend-mode: color-dodge;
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
  max-width: 520px;
}

.hero-eyebrow {
  letter-spacing: 2px;
  font-size: 13px;
  font-weight: 600;
  color: #6366f1;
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

.hero-actions {
  display: flex;
  gap: 12px;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 18px;
  padding: 26px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 22px 44px rgba(30, 64, 175, 0.16);
}

.hero-stat {
  display: flex;
  align-items: center;
  gap: 18px;
}

.stat-icon {
  width: 54px;
  height: 54px;
  border-radius: 20px;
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

.forum-main {
  padding: 0 clamp(20px, 5vw, 40px) 56px;
}

.forum-layout {
  width: min(100%, var(--content-max-width));
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(0, 0.9fr);
  gap: 28px;
  align-items: start;
}

.forum-card {
  border-radius: 26px;
  border: none;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 22px 44px rgba(99, 102, 241, 0.14);
}

.posts-card {
  display: flex;
  flex-direction: column;
  gap: 22px;
  padding: 0 0 24px;
}

.posts-card :deep(.el-card__header) {
  padding: 26px 32px 0;
  border-bottom: none;
}

.posts-header {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.header-meta h2 {
  margin: 0;
  font-size: 24px;
  color: #0f172a;
}

.header-meta p {
  margin: 6px 0 0;
  color: #64748b;
  font-size: 14px;
}

.category-tabs {
  --el-tabs-header-height: auto;
}

.category-tabs :deep(.el-tabs__header) {
  margin: 0;
}

.category-tabs :deep(.el-tabs__nav-wrap::after) {
  display: none;
}

.category-tabs :deep(.el-tabs__item) {
  padding: 10px 18px;
  border-radius: 999px;
  margin-right: 12px;
  background: rgba(248, 250, 255, 0.86);
  transition: all 0.2s ease;
}

.category-tabs :deep(.el-tabs__item.is-active) {
  background: #6366f1;
  color: #fff;
}

.table-wrapper {
  padding: 0 32px;
}

:deep(.el-table) {
  border-radius: 20px;
  overflow: hidden;
}

:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table__row:hover) {
  background: rgba(99, 102, 241, 0.08);
}

.post-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-text {
  color: #1f2937;
  font-weight: 500;
}

.title-text:hover {
  color: #4f46e5;
}

.author-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #475569;
}

.forum-pagination {
  padding: 0 32px;
  display: flex;
  justify-content: center;
}

.forum-sidebar {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.quick-card,
.tip-card {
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

.highlight {
  margin-top: 18px;
  padding: 18px;
  border-radius: 20px;
  background: rgba(236, 252, 203, 0.6);
  color: #3f6212;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.highlight-label {
  font-size: 13px;
  letter-spacing: 1.5px;
  text-transform: uppercase;
}

.highlight-title {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1c1917;
}

.highlight-meta {
  margin: 0;
  font-size: 13px;
  color: #6b7280;
}

.quick-action {
  margin-top: 18px;
  align-self: flex-start;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border-radius: 999px;
}

.quick-icon {
  font-size: 16px;
}

.tip-list {
  margin: 18px 0 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  color: #475569;
  font-size: 14px;
}

@media (max-width: 1200px) {
  .hero-body {
    flex-direction: column;
    align-items: stretch;
  }

  .hero-stats {
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  }

  .forum-layout {
    grid-template-columns: 1fr;
  }

  .forum-sidebar {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .forum-card {
    flex: 1 1 280px;
  }
}

@media (max-width: 768px) {
  .forum-hero {
    padding: 38px 0;
  }

  .posts-card {
    padding-bottom: 18px;
  }

  .table-wrapper,
  .forum-pagination {
    padding: 0 20px;
  }
}

@media (max-width: 560px) {
  .hero-actions {
    flex-direction: column;
    align-items: flex-start;
  }

  .category-tabs :deep(.el-tabs__item) {
    margin-right: 8px;
  }

  .forum-sidebar {
    flex-direction: column;
  }
}
</style>

