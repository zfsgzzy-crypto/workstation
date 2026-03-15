<template>
  <div class="login-container">
    <div class="login-card">
      <!-- 装饰性 Logo / 标题区域 -->
      <div class="brand">
        <h1>工作站</h1>
        <p>欢迎回来，请登录您的账号</p>
      </div>

      <form @submit.prevent="handleLogin" class="login-form">
        <!-- 用户名输入框 -->
        <div class="input-group" :class="{ 'focused': focusedField === 'username' }">
          <label for="username">用户名</label>
          <div class="input-wrapper">
            <span class="icon">👤</span>
            <input
              type="text"
              id="username"
              v-model="form.username"
              placeholder="请输入用户名"
              @focus="focusedField = 'username'"
              @blur="focusedField = ''"
              required
            />
          </div>
        </div>

        <!-- 密码输入框 -->
        <div class="input-group" :class="{ 'focused': focusedField === 'password' }">
          <label for="password">密码</label>
          <div class="input-wrapper">
            <span class="icon">🔒</span>
            <input
              :type="showPassword ? 'text' : 'password'"
              id="password"
              v-model="form.password"
              placeholder="请输入密码"
              @focus="focusedField = 'password'"
              @blur="focusedField = ''"
              required
            />
            <button
              type="button"
              class="password-toggle"
              @click="togglePassword"
              tabindex="-1"
            >
              {{ showPassword ? '🙈' : '👁️' }}
            </button>
          </div>
        </div>

        <!-- 错误信息 -->
        <transition name="fade">
          <p v-if="errorMsg" class="error-message">{{ errorMsg }}</p>
        </transition>

        <!-- 登录按钮 -->
        <button type="submit" class="login-button" :disabled="loading">
          <span v-if="!loading">登录</span>
          <span v-else class="loader"></span>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { request } from '@/utils/request' 

const form = ref({ username: '', password: '' })
const loading = ref(false)
const errorMsg = ref('')
const router = useRouter()

// 用于输入框焦点样式
const focusedField = ref('')
// 密码显示切换
const showPassword = ref(false)

const togglePassword = () => {
  showPassword.value = !showPassword.value
}

const handleLogin = async () => {
  loading.value = true
  errorMsg.value = ''
  try {
    // 使用 request 函数，它会自动拼接环境变量中的 API_BASE
    const data = await request('/users/login/', {
      method: 'POST',
      body: JSON.stringify(form.value)
    })
    
    // 登录成功
    localStorage.setItem('token', data.access_token)
    router.push('/dashboard/home')
  } catch (error) {
    errorMsg.value = error.message || '登录失败'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 全局背景与容器 */
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  padding: 1rem;
}

/* 登录卡片 - 毛玻璃效果 */
.login-card {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 20px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2), 0 6px 12px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 420px;
  padding: 2.5rem 2rem;
  transition: transform 0.3s ease;
}

.login-card:hover {
  transform: translateY(-5px);
}

/* 品牌区域 */
.brand {
  text-align: center;
  margin-bottom: 2rem;
}

.brand h1 {
  font-size: 2.2rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 0.25rem;
  letter-spacing: -0.5px;
}

.brand p {
  color: #666;
  font-size: 0.95rem;
}

/* 表单 */
.login-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

/* 输入组 */
.input-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.input-group label {
  font-size: 0.9rem;
  font-weight: 600;
  color: #555;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  transition: color 0.2s;
}

.input-group.focused label {
  color: #667eea;
}

/* 输入框包装器 */
.input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  border: 1px solid #ddd;
  border-radius: 12px;
  background: white;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.input-group.focused .input-wrapper {
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* 图标 */
.icon {
  padding: 0 0.75rem;
  font-size: 1.2rem;
  color: #999;
  user-select: none;
}

/* 输入框 */
.input-wrapper input {
  flex: 1;
  border: none;
  padding: 0.85rem 0.5rem 0.85rem 0;
  font-size: 1rem;
  background: transparent;
  outline: none;
  color: #333;
}

.input-wrapper input::placeholder {
  color: #aaa;
  font-size: 0.95rem;
}

/* 密码显示切换按钮 */
.password-toggle {
  background: none;
  border: none;
  padding: 0 0.75rem;
  font-size: 1.2rem;
  cursor: pointer;
  color: #999;
  transition: color 0.2s;
}

.password-toggle:hover {
  color: #667eea;
}

/* 错误信息 */
.error-message {
  background: #fee2e2;
  color: #b91c1c;
  padding: 0.75rem 1rem;
  border-radius: 10px;
  font-size: 0.9rem;
  text-align: center;
  border-left: 4px solid #ef4444;
  margin: 0.5rem 0 0;
}

/* 错误消息淡入淡出动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* 登录按钮 */
.login-button {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 12px;
  padding: 1rem;
  font-size: 1.1rem;
  font-weight: 600;
  color: white;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  margin-top: 0.5rem;
  display: flex;
  justify-content: center;
  align-items: center;
  height: 56px;
}

.login-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.login-button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  background: linear-gradient(135deg, #a0aec0 0%, #718096 100%);
}

/* 加载旋转器 */
.loader {
  width: 24px;
  height: 24px;
  border: 3px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  border-top-color: white;
  animation: spin 1s ease-in-out infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 额外链接 */
.extra-links {
  display: flex;
  justify-content: space-between;
  font-size: 0.9rem;
  margin-top: 1rem;
}

.extra-links a {
  color: #667eea;
  text-decoration: none;
  transition: color 0.2s;
}

.extra-links a:hover {
  color: #5a67d8;
  text-decoration: underline;
}

/* 响应式调整 */
@media (max-width: 480px) {
  .login-card {
    padding: 2rem 1.5rem;
  }
  .brand h1 {
    font-size: 1.8rem;
  }
}
</style>