<template>
  <div class="editor-container">
    <div class="editor-header">
      <h2>{{ isNew ? '新建笔记' : '编辑笔记' }}</h2>
      <div class="header-actions">
        <button class="btn-secondary" @click="goBack">返回列表</button>
        <button class="btn-primary" @click="saveNote" :disabled="saving">
          {{ saving ? '保存中...' : '保存' }}
        </button>
      </div>
    </div>

    <div class="editor-main">
      <!-- 左侧编辑区 -->
      <div class="editor-left">
        <div class="form-group">
          <label for="title">标题</label>
          <input
            type="text"
            id="title"
            v-model="note.title"
            placeholder="输入标题"
          />
        </div>

        <div class="form-group editor-content-group">
          <label for="content">内容 (支持 Markdown)</label>
          <div class="textarea-wrapper">
            <textarea
              id="content"
              ref="textareaRef"
              v-model="note.content"
              placeholder="使用 Markdown 编写..."
            ></textarea>
          </div>
          <!-- 工具栏 -->
          <div class="editor-toolbar">
            <button type="button" @click="insertMarkdown('h1')" title="一级标题">H1</button>
            <button type="button" @click="insertMarkdown('h2')" title="二级标题">H2</button>
            <button type="button" @click="insertMarkdown('h3')" title="三级标题">H3</button>
            <button type="button" @click="insertMarkdown('h4')" title="四级标题">H4</button>
            <button type="button" @click="insertMarkdown('h5')" title="五级标题">H5</button>
            <span class="separator"></span>
            <button type="button" @click="insertMarkdown('ul')" title="无序列表">
              <i class="fas fa-list-ul"></i>
            </button>
            <button type="button" @click="insertMarkdown('ol')" title="有序列表">
              <i class="fas fa-list-ol"></i>
            </button>
          </div>
        </div>
      </div>

      <!-- 右侧预览区 -->
      <div class="editor-right">
        <label>预览</label>
        <div class="preview-content-wrapper">
          <div class="preview-content" v-html="renderedContent"></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { request } from '@/utils/request'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css'

// 配置 marked，支持换行和 GitHub 风格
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

const route = useRoute()
const router = useRouter()

const isNew = computed(() => route.path.endsWith('/new'))
const noteId = computed(() => route.params.id)

const note = ref({ title: '', content: '' })
const saving = ref(false)
const textareaRef = ref(null)

onMounted(async () => {
  if (!isNew.value && noteId.value) {
    try {
      note.value = await request(`/notes/${noteId.value}/`)
    } catch (error) {
      console.error('加载笔记失败', error)
      router.push('/dashboard/notes')
    }
  }
})

const renderedContent = computed(() => {
  if (!note.value.content) return ''
  try {
    return marked.parse(note.value.content)
  } catch (e) {
    console.error(e)
    return note.value.content
  }
})

const goBack = () => {
  router.push('/dashboard/notes')
}

const saveNote = async () => {
  if (!note.value.title.trim()) {
    alert('标题不能为空')
    return
  }
  saving.value = true
  try {
    if (isNew.value) {
      await request('/notes/', {
        method: 'POST',
        body: JSON.stringify(note.value)
      })
    } else {
      await request(`/notes/${noteId.value}/`, {
        method: 'PUT',
        body: JSON.stringify(note.value)
      })
    }
    router.push('/dashboard/notes')
  } catch (error) {
    alert(error.message)
  } finally {
    saving.value = false
  }
}

// 插入 Markdown 格式
const insertMarkdown = (type) => {
  const textarea = textareaRef.value
  if (!textarea) return
  const start = textarea.selectionStart
  const end = textarea.selectionEnd
  const selectedText = note.value.content.substring(start, end)
  const before = note.value.content.substring(0, start)
  const after = note.value.content.substring(end)

  let newText = ''
  let cursorPos = start

  switch (type) {
    case 'h1':
      newText = before + '# ' + selectedText + after
      cursorPos = start + 2 + selectedText.length
      break
    case 'h2':
      newText = before + '## ' + selectedText + after
      cursorPos = start + 3 + selectedText.length
      break
    case 'h3':
      newText = before + '### ' + selectedText + after
      cursorPos = start + 4 + selectedText.length
      break
    case 'h4':
      newText = before + '#### ' + selectedText + after
      cursorPos = start + 5 + selectedText.length
      break
    case 'h5':
      newText = before + '##### ' + selectedText + after
      cursorPos = start + 6 + selectedText.length
      break
    case 'ul':
      const ulLines = selectedText.split('\n')
      const newUlLines = ulLines.map(line => line.trim() ? `- ${line}` : line).join('\n')
      newText = before + newUlLines + after
      cursorPos = start + newUlLines.length
      break
    case 'ol':
      const olLines = selectedText.split('\n')
      const newOlLines = olLines.map((line, index) => line.trim() ? `${index + 1}. ${line}` : line).join('\n')
      newText = before + newOlLines + after
      cursorPos = start + newOlLines.length
      break
    default:
      return
  }

  note.value.content = newText

  // 设置光标位置
  nextTick(() => {
    textarea.focus()
    textarea.setSelectionRange(cursorPos, cursorPos)
  })
}
</script>

<style scoped>
/* 整体容器 */
.editor-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 24px;
  padding: 24px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
}

/* 头部 */
.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.editor-header h2 {
  font-size: 1.5rem;
  color: #1e293b;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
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

.btn-primary {
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
  border-radius: 40px;
  padding: 12px 28px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 15px 25px rgba(102, 126, 234, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 左右主区域 */
.editor-main {
  display: flex;
  flex: 1;
  gap: 24px;
  min-height: 0;
}

/* 左侧编辑区 */
.editor-left {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 500;
  color: #555;
}

.form-group input {
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  font-size: 1rem;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* 内容区域组（包含 textarea 和工具栏） */
.editor-content-group {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-height: 0;
}

.textarea-wrapper {
  flex: 1;
  position: relative;
  min-height: 0;
}

.textarea-wrapper textarea {
  width: 100%;
  height: 100%;
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  font-size: 1rem;
  font-family: inherit;
  resize: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  box-sizing: border-box;
}

.textarea-wrapper textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* 自定义滚动条（针对 textarea 和预览内容） */
.textarea-wrapper textarea::-webkit-scrollbar,
.preview-content-wrapper::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

.textarea-wrapper textarea::-webkit-scrollbar-track,
.preview-content-wrapper::-webkit-scrollbar-track {
  background: transparent;
  margin: 4px; /* 与边缘产生间距 */
}

.textarea-wrapper textarea::-webkit-scrollbar-thumb,
.preview-content-wrapper::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}

.textarea-wrapper textarea::-webkit-scrollbar-thumb:hover,
.preview-content-wrapper::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* Firefox 滚动条（细） */
.textarea-wrapper textarea {
  scrollbar-width: thin;
  scrollbar-color: #cbd5e1 transparent;
}

/* 工具栏 */
.editor-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 8px 0;
  border-top: 1px solid #e2e8f0;
  margin-top: 4px;
}

.editor-toolbar button {
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 6px 12px;
  font-size: 0.9rem;
  font-weight: 500;
  color: #334155;
  cursor: pointer;
  transition: background 0.2s;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.editor-toolbar button:hover {
  background: #e2e8f0;
  border-color: #94a3b8;
}

.editor-toolbar .separator {
  width: 1px;
  background: #cbd5e1;
  margin: 0 4px;
}

/* 右侧预览区 */
.editor-right {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f9fafb;
  border-radius: 16px;
  padding: 16px;
  min-width: 0;
}

.editor-right label {
  font-weight: 500;
  color: #555;
  margin-bottom: 12px;
  display: block;
  flex-shrink: 0;
}

.preview-content-wrapper {
  flex: 1;
  overflow-y: auto;
  min-height: 0;
  padding-right: 4px; /* 给滚动条留一点空间 */
}

/* 预览内容样式 - 修改左右内边距为0，与标签左对齐 */
.preview-content {
  font-size: 1rem;
  line-height: 1.6;
  color: #1e293b;
  word-break: break-word;
  padding: 0; /* 不再额外添加左右内边距，由父容器提供 */
}

/* 预览列表样式优化 */
.preview-content :deep(ol) {
  padding-left: 24px;
}
.preview-content :deep(ol li) {
  list-style-type: decimal;
  font-weight: 500; /* 序号加粗 */
  color: #1e293b;
}
.preview-content :deep(ol li::marker) {
  color: #667eea; /* 序号颜色 */
  font-weight: 700;
}

.preview-content :deep(ul) {
  padding-left: 24px;
}
.preview-content :deep(ul li) {
  list-style-type: disc;
}
.preview-content :deep(ul li::marker) {
  color: #667eea;
  font-size: 1.2em;
}

.preview-content :deep(li) {
  margin-bottom: 4px;
}

/* 其他 Markdown 样式 */
.preview-content :deep(h1) { font-size: 1.8rem; margin: 0.5rem 0; }
.preview-content :deep(h2) { font-size: 1.5rem; margin: 0.5rem 0; }
.preview-content :deep(p) { margin: 0.5rem 0; }
.preview-content :deep(code) { background: #f0f0f0; padding: 2px 4px; border-radius: 4px; }
.preview-content :deep(pre) { background: #f0f0f0; padding: 12px; border-radius: 8px; overflow-x: auto; }

/* 响应式 */
@media (max-width: 768px) {
  .editor-main {
    flex-direction: column;
  }
  .editor-right {
    min-height: 300px;
  }
}
</style>