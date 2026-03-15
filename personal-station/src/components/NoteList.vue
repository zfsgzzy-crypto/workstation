<template>
  <div class="notes-container">
    <!-- 页面头部（固定） -->
    <div class="notes-header">
      <h1 class="page-title">
        <i class="fas fa-note-sticky"></i> 笔记
      </h1>
      <div class="header-actions">
        <div class="search-box">
          <i class="fas fa-search"></i>
          <input
            type="text"
            v-model="searchQuery"
            placeholder="搜索笔记..."
            @input="filterNotes"
          />
        </div>
        <button class="btn-primary" @click="createNewNote">
          <i class="fas fa-plus"></i> 新建笔记
        </button>
      </div>
    </div>

    <!-- 可滚动的卡片区域 -->
    <div class="notes-scroll-area">
      <div v-if="loading" class="loading-state">
        <i class="fas fa-spinner fa-spin"></i> 加载中...
      </div>
      <div v-else-if="filteredNotes.length === 0" class="empty-state">
        <i class="fas fa-note-sticky empty-icon"></i>
        <p>暂无笔记，点击“新建笔记”开始记录</p>
      </div>
      <div v-else class="notes-grid">
        <div
          v-for="note in filteredNotes"
          :key="note.id"
          class="note-card"
          @click="editNote(note)"
        >
          <div class="card-accent"></div>
          <div class="card-content">
            <div class="note-card-header">
              <h3 class="note-title">{{ note.title || '无标题' }}</h3>
              <button class="delete-btn" @click.stop="confirmDelete(note)">
                <i class="fas fa-trash-alt"></i>
              </button>
            </div>
            <div class="note-preview">
              <div
                v-if="note.content"
                class="preview-markdown"
                v-html="renderMarkdown(note.content)"
              ></div>
              <p v-else class="no-content">无内容</p>
            </div>
            <div class="note-meta">
              <span class="meta-item">
                <i class="far fa-calendar-plus"></i> 创建: {{ formatDate(note.created_at) }}
              </span>
              <span class="meta-item">
                <i class="far fa-calendar-check"></i> 更新: {{ formatDate(note.updated_at) }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 删除确认对话框 -->
    <div v-if="showDeleteConfirm" class="modal-overlay" @click.self="cancelDelete">
      <div class="modal-content confirm-dialog">
        <div class="modal-header">
          <h2>确认删除</h2>
          <button class="close-btn" @click="cancelDelete">&times;</button>
        </div>
        <div class="modal-body">
          <p>确定要删除笔记《{{ noteToDelete?.title }}》吗？此操作不可恢复。</p>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="cancelDelete">取消</button>
          <button class="btn-danger" @click="deleteNote">删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { request } from '@/utils/request'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'

// 配置 marked（与 NoteEditor.vue 保持一致）
marked.setOptions({
  breaks: true,
  gfm: true,
  highlight: function (code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  }
})

const router = useRouter()
const route = useRoute()

const notes = ref([])
const searchQuery = ref('')
const loading = ref(false)
const showDeleteConfirm = ref(false)
const noteToDelete = ref(null)

// 过滤后的笔记
const filteredNotes = computed(() => {
  if (!searchQuery.value) return notes.value
  const q = searchQuery.value.toLowerCase()
  return notes.value.filter(note => 
    note.title.toLowerCase().includes(q) || 
    note.content.toLowerCase().includes(q)
  )
})

// 获取笔记列表
const fetchNotes = async () => {
  loading.value = true
  try {
    notes.value = await request('/notes/')
  } catch (error) {
    console.error('获取笔记失败', error)
  } finally {
    loading.value = false
  }
}

// 监听路由变化（当从编辑器返回时重新获取）
watch(() => route.path, (newPath) => {
  if (newPath === '/dashboard/notes') {
    fetchNotes()
  }
}, { immediate: true })

onMounted(fetchNotes)

const createNewNote = () => {
  router.push('/dashboard/notes/new')
}

const editNote = (note) => {
  router.push(`/dashboard/notes/${note.id}`)
}

const confirmDelete = (note) => {
  noteToDelete.value = note
  showDeleteConfirm.value = true
}

const cancelDelete = () => {
  showDeleteConfirm.value = false
  noteToDelete.value = null
}

const deleteNote = async () => {
  if (!noteToDelete.value) return
  try {
    await request(`/notes/${noteToDelete.value.id}/`, { method: 'DELETE' })
    notes.value = notes.value.filter(n => n.id !== noteToDelete.value.id)
  } catch (error) {
    console.error('删除失败', error)
  } finally {
    cancelDelete()
  }
}

// 辅助函数
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const renderMarkdown = (content) => {
  if (!content) return ''
  try {
    return marked.parse(content)
  } catch (e) {
    console.error('Markdown 解析失败', e)
    return content
  }
}
</script>

<style scoped>
/* 全局容器 */
.notes-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* 页面头部（固定） */
.notes-header {
  flex-shrink: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;
}

.page-title {
  font-size: 1.8rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.page-title i {
  color: #667eea;
  font-size: 1.8rem;
}

.header-actions {
  display: flex;
  gap: 16px;
  align-items: center;
}

.search-box {
  display: flex;
  align-items: center;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(10px);
  border-radius: 40px;
  padding: 8px 20px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.8);
  transition: box-shadow 0.3s;
}

.search-box:focus-within {
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
  border-color: #667eea;
}

.search-box i {
  color: #8b9dc3;
  margin-right: 10px;
  font-size: 1.1rem;
}

.search-box input {
  border: none;
  background: transparent;
  outline: none;
  font-size: 1rem;
  width: 220px;
  color: #1e2b4f;
}

.search-box input::placeholder {
  color: #a0b3d9;
}

.btn-primary {
  background: linear-gradient(145deg, #667eea, #5b67d8);
  border: none;
  border-radius: 40px;
  padding: 12px 28px;
  color: white;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.btn-primary:hover {
  transform: translateY(-3px);
  box-shadow: 0 15px 25px rgba(102, 126, 234, 0.4);
}

/* 可滚动区域 */
.notes-scroll-area {
  flex: 1;
  overflow-y: auto;
  min-height: 0;
  padding-right: 4px; /* 给滚动条留点空间 */
}

/* 加载状态 */
.loading-state {
  text-align: center;
  padding: 60px;
  font-size: 1.2rem;
  color: #5b67d8;
  background: rgba(255,255,255,0.5);
  border-radius: 40px;
  backdrop-filter: blur(10px);
  margin-top: 40px;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 80px 20px;
  background: white;
  border-radius: 24px;
  color: #5b6e8c;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
  margin-top: 40px;
}

.empty-icon {
  font-size: 5rem;
  color: #b3c7e5;
  margin-bottom: 16px;
}

/* 笔记网格 */
.notes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 28px;
}

/* 卡片 */
.note-card {
  background: white;
  border-radius: 24px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
  transition: all 0.3s ease;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  position: relative;
}

.note-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 30px rgba(102, 126, 234, 0.15);
}

/* 顶部渐变装饰条 */
.card-accent {
  height: 6px;
  background: linear-gradient(90deg, #667eea, #9f7aea, #ed64a6);
  width: 100%;
}

.card-content {
  padding: 24px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.note-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.note-title {
  font-size: 1.3rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  word-break: break-word;
  line-height: 1.4;
  flex: 1;
}

.delete-btn {
  background: rgba(0, 0, 0, 0.03);
  border: none;
  color: #94a3b8;
  cursor: pointer;
  padding: 8px;
  border-radius: 50%;
  transition: all 0.2s;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.delete-btn:hover {
  background: #fee2e2;
  color: #ef4444;
  transform: scale(1.1);
}

.note-preview {
  margin-bottom: 20px;
  flex: 1;
  min-height: 72px;
}

/* 预览内容使用 Markdown 渲染，并限制 3 行 */
.preview-markdown {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  font-size: 0.95rem;
  line-height: 1.6;
  color: #475569;
  word-break: break-word;
}

/* 预览样式与编辑器一致 */
.preview-markdown :deep(p) {
  margin: 0 0 8px;
}
.preview-markdown :deep(ul), .preview-markdown :deep(ol) {
  margin: 0 0 8px 20px;
}
.preview-markdown :deep(li) {
  margin-bottom: 4px;
}
.preview-markdown :deep(ol li) {
  list-style-type: decimal;
  font-weight: 500;
  color: #1e293b;
}
.preview-markdown :deep(ol li::marker) {
  color: #667eea;
  font-weight: 700;
}
.preview-markdown :deep(ul li) {
  list-style-type: disc;
}
.preview-markdown :deep(ul li::marker) {
  color: #667eea;
  font-size: 1.2em;
}
.preview-markdown :deep(h1), .preview-markdown :deep(h2), .preview-markdown :deep(h3) {
  font-size: 1rem;
  margin: 0 0 4px;
}
.preview-markdown :deep(code) {
  background: #e2e8f0;
  padding: 2px 4px;
  border-radius: 4px;
}
.preview-markdown :deep(pre) {
  background: #e2e8f0;
  padding: 8px;
  border-radius: 8px;
  overflow-x: auto;
}

.no-content {
  color: #94a3b8;
  font-style: italic;
  margin: 0;
}

.note-meta {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.8rem;
  color: #64748b;
  border-top: 1px solid rgba(203, 213, 225, 0.4);
  padding-top: 16px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.meta-item i {
  width: 18px;
  color: #94a3b8;
  font-size: 0.9rem;
}

/* 删除确认对话框 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(8px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 24px;
  width: 90%;
  max-width: 400px;
  box-shadow: 0 30px 60px rgba(0, 0, 0, 0.2);
  animation: modalSlide 0.2s ease;
}

@keyframes modalSlide {
  from { transform: translateY(30px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 24px 16px;
}

.modal-header h2 {
  font-size: 1.5rem;
  margin: 0;
  color: #1e293b;
}

.close-btn {
  background: none;
  border: none;
  font-size: 2rem;
  line-height: 1;
  cursor: pointer;
  color: #94a3b8;
}

.close-btn:hover {
  color: #1e293b;
}

.modal-body {
  padding: 8px 24px 24px;
  color: #334155;
}

.modal-footer {
  padding: 0 24px 24px;
  display: flex;
  justify-content: flex-end;
  gap: 16px;
}

.btn-secondary {
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 40px;
  padding: 10px 24px;
  font-weight: 500;
  color: #334155;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-secondary:hover {
  background: #e2e8f0;
}

.btn-danger {
  background: #ef4444;
  border: none;
  border-radius: 40px;
  padding: 10px 24px;
  font-weight: 600;
  color: white;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 8px 16px rgba(239, 68, 68, 0.2);
}

.btn-danger:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 20px rgba(239, 68, 68, 0.3);
}

/* 响应式 */
@media (max-width: 768px) {
  .notes-container {
    padding: 16px;
  }
  .notes-header {
    flex-direction: column;
    align-items: stretch;
  }
  .header-actions {
    flex-direction: column;
  }
  .search-box {
    width: 100%;
  }
  .search-box input {
    width: 100%;
  }
  .btn-primary {
    width: 100%;
    justify-content: center;
  }
  .notes-grid {
    grid-template-columns: 1fr;
  }
}
</style>