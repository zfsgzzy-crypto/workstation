<template>
  <div class="chat-container">
    <!-- 页面头部：标题在左，设置按钮在右 -->
    <div class="chat-header">
      <h1 class="page-title">
        <i class="fas fa-robot"></i> 小助手
      </h1>
      <button class="settings-btn" @click="openSettings">
        <i class="fas fa-cog"></i>
      </button>
    </div>

    <!-- 对话卡片 -->
    <div class="chat-card">
      <div class="messages-area" ref="messagesArea">
        <div
          v-for="(msg, index) in messages"
          :key="index"
          class="message"
          :class="msg.role"
        >
          <div class="avatar">
            <img :src="msg.role === 'user' ? userAvatar : assistantAvatar" />
          </div>
          <div class="bubble" v-html="renderMessage(msg.content)"></div>
        </div>
        <div v-if="loading" class="message assistant">
          <div class="avatar">
            <img :src="assistantAvatar" />
          </div>
          <div class="bubble thinking">正在思考...</div>
        </div>
      </div>
    </div>

    <!-- 输入框区域 -->
    <div class="input-area">
      <input
        type="text"
        v-model="inputMessage"
        placeholder="输入你的问题..."
        @keyup.enter="sendMessage"
        :disabled="loading"
      />
      <button @click="sendMessage" :disabled="loading || !inputMessage.trim()">
        发送
      </button>
    </div>

    <!-- 设置弹窗 -->
    <div v-if="showSettings" class="modal-overlay" @click.self="closeSettings">
      <div class="modal-content">
        <div class="modal-header">
          <h2>API 设置</h2>
          <button class="close-btn" @click="closeSettings">&times;</button>
        </div>
        <div class="modal-body">
          <form @submit.prevent="saveSettings">
            <div class="form-group">
              <label>API Key</label>
              <input type="text" v-model="apiKey" placeholder="输入你的智谱 API Key" />
              <small>从 <a href="https://open.bigmodel.cn/" target="_blank">智谱开放平台</a> 获取</small>
            </div>
            <div class="form-group">
              <label>模型类型</label>
              <select v-model="model">
                <option value="glm-4.7-flash">glm-4.7-flash</option>
              </select>
            </div>
            <div class="form-actions">
              <button type="button" class="btn-secondary" @click="closeSettings">取消</button>
              <button type="submit" class="btn-primary">保存</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { request } from '@/utils/request'
import { marked } from 'marked'

// 头像
const userAvatar = ref('')
const assistantAvatar = 'https://api.dicebear.com/7.x/bottts/svg?seed=assistant'

// 获取用户头像
const fetchUserProfile = async () => {
  try {
    const data = await request('/users/profile/')
    userAvatar.value = data.avatar || 'https://api.dicebear.com/7.x/avataaars/svg?seed=default'
  } catch {
    userAvatar.value = 'https://api.dicebear.com/7.x/avataaars/svg?seed=default'
  }
}
onMounted(fetchUserProfile)

// 消息列表
const messages = ref([
  { role: 'assistant', content: '你好！我是你的智能助手，有什么可以帮你的吗？' }
])
const inputMessage = ref('')
const loading = ref(false)
const messagesArea = ref(null)

// 设置相关
const showSettings = ref(false)
const apiKey = ref('')
const model = ref('glm-4.7-flash')

// 从后端加载配置
const fetchLLMConfig = async () => {
  try {
    const config = await request('/assistant/config/')
    apiKey.value = config.api_key || ''
    model.value = config.model || 'glm-4.7-flash'
  } catch (error) {
    console.error('获取 LLM 配置失败', error)
  }
}
onMounted(fetchLLMConfig)

const openSettings = () => {
  showSettings.value = true
}
const closeSettings = () => {
  showSettings.value = false
}
const saveSettings = async () => {
  try {
    await request('/assistant/config/', {
      method: 'PUT',
      body: JSON.stringify({
        api_key: apiKey.value,
        model: model.value
      })
    })
    closeSettings()
  } catch (error) {
    alert('保存失败：' + error.message)
  }
}

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim() || loading.value) return

  const userMsg = inputMessage.value
  messages.value.push({ role: 'user', content: userMsg })
  inputMessage.value = ''
  loading.value = true
  scrollToBottom()

  try {
    if (!apiKey.value) {
      throw new Error('请先在设置中填写 API Key')
    }

    const response = await fetch('https://open.bigmodel.cn/api/paas/v4/chat/completions', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiKey.value}`
      },
      body: JSON.stringify({
        model: model.value,
        messages: messages.value.map(({ role, content }) => ({ role, content })),
        stream: false
      })
    })

    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.error?.message || '请求失败')
    }

    const data = await response.json()
    const reply = data.choices[0].message.content
    messages.value.push({ role: 'assistant', content: reply })
  } catch (error) {
    messages.value.push({ role: 'assistant', content: `错误：${error.message}` })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesArea.value) {
    messagesArea.value.scrollTop = messagesArea.value.scrollHeight
  }
}

// 渲染消息（支持简单 Markdown）
const renderMessage = (content) => {
  if (!content) return ''
  try {
    return marked.parse(content)
  } catch {
    return content
  }
}
</script>

<style scoped>
.chat-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  height: 100%;
}

/* 页面头部 */
.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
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

.settings-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: #94a3b8;
  cursor: pointer;
  transition: color 0.2s, transform 0.2s;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.settings-btn:hover {
  color: #667eea;
  background: rgba(102, 126, 234, 0.1);
  transform: rotate(30deg);
}

/* 对话卡片 */
.chat-card {
  background: white;
  border-radius: 24px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  margin-bottom: 16px;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  background: #f9fafc;
}

.message {
  display: flex;
  margin-bottom: 20px;
  align-items: flex-start;
}

.message.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  overflow: hidden;
  margin: 0 12px;
  border: 2px solid #667eea;
  flex-shrink: 0;
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.bubble {
  max-width: 70%;
  padding: 12px 18px;
  border-radius: 20px;
  background: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  line-height: 1.5;
  word-break: break-word;
}

.message.user .bubble {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
}

.bubble.thinking {
  color: #94a3b8;
  font-style: italic;
}

/* Markdown 样式 */
.bubble :deep(p) { margin: 0 0 8px; }
.bubble :deep(ul), :deep(ol) { margin: 0 0 8px 20px; }
.bubble :deep(h1), :deep(h2), :deep(h3) { font-size: 1.2rem; margin: 0 0 8px; }
.bubble :deep(code) { background: rgba(0,0,0,0.05); padding: 2px 4px; border-radius: 4px; }
.bubble :deep(pre) { background: rgba(0,0,0,0.05); padding: 8px; border-radius: 8px; overflow-x: auto; }
.message.user .bubble :deep(code) { background: rgba(255,255,255,0.2); }

/* 输入框区域 */
.input-area {
  display: flex;
  gap: 12px;
  background: white;
  border-radius: 24px;
  padding: 16px 24px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
}

.input-area input {
  flex: 1;
  padding: 12px 18px;
  border: 1px solid #e2e8f0;
  border-radius: 40px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.input-area input:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.input-area input:disabled {
  background: #f1f5f9;
  cursor: not-allowed;
}

.input-area button {
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
  border-radius: 40px;
  padding: 0 28px;
  color: white;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.input-area button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
}

.input-area button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 设置弹窗（复用首页的模态框样式） */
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
  max-width: 500px;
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
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-weight: 600;
  color: #334155;
  margin-bottom: 8px;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  font-size: 1rem;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-group small {
  display: block;
  color: #64748b;
  margin-top: 4px;
  font-size: 0.8rem;
}

.form-group a {
  color: #667eea;
  text-decoration: none;
}

.form-group a:hover {
  text-decoration: underline;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
  margin-top: 24px;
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
  border: none;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 15px 25px rgba(102, 126, 234, 0.4);
}

/* 响应式 */
@media (max-width: 768px) {
  .chat-container {
    padding: 16px;
  }
  .bubble {
    max-width: 85%;
  }
}
</style>