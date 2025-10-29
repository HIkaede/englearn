<template>
  <div class="forum-container">
    <el-button @click="$router.back()" class="back-btn" icon="ArrowLeft">返回</el-button>
    
    <div class="forum-content">
      <el-card class="header-card">
        <div class="forum-header">
          <h2>讨论区</h2>
          <el-button type="primary" @click="showCreateDialog = true">
            <el-icon><Plus /></el-icon>
            发帖
          </el-button>
        </div>
        
        <el-tabs v-model="activeCategory" @tab-change="loadPosts">
          <el-tab-pane label="全部" name=""></el-tab-pane>
          <el-tab-pane label="讨论" name="discussion"></el-tab-pane>
          <el-tab-pane label="问题" name="question"></el-tab-pane>
          <el-tab-pane label="分享" name="share"></el-tab-pane>
          <el-tab-pane label="其他" name="other"></el-tab-pane>
        </el-tabs>
      </el-card>

      <el-card class="posts-card">
        <div class="table-wrapper">
          <el-table :data="posts" :border="false" style="width: 100%" @row-click="goToPost">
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
          <el-table-column label="作者" width="120">
            <template #default="{ row }">
              <div class="author-info">
                <el-avatar :src="row.author.avatar" :size="30">
                  {{ row.author.nickname?.[0] || 'U' }}
                </el-avatar>
                <span>{{ row.author.nickname }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="view_count" label="浏览" width="80"></el-table-column>
          <el-table-column prop="comment_count" label="回复" width="80"></el-table-column>
          <el-table-column prop="like_count" label="点赞" width="80"></el-table-column>
          <el-table-column label="发布时间" width="160">
            <template #default="{ row }">
              {{ formatTime(row.created_at) }}
            </template>
          </el-table-column>
          </el-table>
        </div>

        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="loadPosts"
          style="margin-top: 20px; text-align: center;"
        />
      </el-card>
    </div>

    <!-- 创建帖子对话框 -->
    <el-dialog v-model="showCreateDialog" title="发表新帖" width="600px">
      <el-form :model="postForm" :rules="postRules" ref="postFormRef" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="postForm.title" placeholder="请输入标题"></el-input>
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="postForm.category" placeholder="请选择分类">
            <el-option label="讨论" value="discussion"></el-option>
            <el-option label="问题" value="question"></el-option>
            <el-option label="分享" value="share"></el-option>
            <el-option label="其他" value="other"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input
            v-model="postForm.content"
            type="textarea"
            :rows="8"
            placeholder="请输入内容"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createPost" :loading="creating">发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { forumAPI } from '@/api/forum'
import { ElMessage } from 'element-plus'

const router = useRouter()

const activeCategory = ref('')
const posts = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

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

const loadPosts = async () => {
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
  }
}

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
      await loadPosts()
    } catch (error) {
      console.error('Create post failed:', error)
    } finally {
      creating.value = false
    }
  })
}

const goToPost = (row) => {
  router.push(`/forum/post/${row.id}`)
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
  loadPosts()
})
</script>

<style scoped>
.forum-container {
  min-height: 100vh;
  background: linear-gradient(150deg, rgba(102, 126, 234, 0.08), rgba(118, 75, 162, 0.08));
  padding: 28px 24px;
  display: flex;
  flex-direction: column;
}

.back-btn {
  align-self: flex-start;
  margin-bottom: 24px;
}

.forum-content {
  width: min(100%, 1200px);
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.header-card,
.posts-card {
  border-radius: var(--card-radius);
  border: none;
  box-shadow: 0 22px 48px rgba(102, 126, 234, 0.12);
}

.forum-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  gap: 16px;
}

.forum-header h2 {
  margin: 0;
  color: #1f2937;
}

.posts-card {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.table-wrapper {
  width: 100%;
  overflow-x: auto;
  border-radius: 14px;
}

.post-title {
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-text {
  cursor: pointer;
  color: #1f2937;
  font-weight: 500;
}

.title-text:hover {
  color: var(--brand-primary);
}

.author-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

:deep(.el-table) {
  min-width: 720px;
}

:deep(.el-table__row) {
  cursor: pointer;
}

:deep(.el-table__row:hover) {
  background: rgba(102, 126, 234, 0.08);
}

.posts-card :deep(.el-pagination) {
  padding: 8px 0;
}

@media (max-width: 768px) {
  .forum-container {
    padding: 22px 18px;
  }

  .forum-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .table-wrapper {
    border-radius: 12px;
  }
}

@media (max-width: 480px) {
  .forum-container {
    padding: 18px 14px;
  }
}
</style>

