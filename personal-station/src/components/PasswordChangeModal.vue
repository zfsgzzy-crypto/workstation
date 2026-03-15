<template>
  <div v-if="show" class="modal-overlay" @click.self="close">
    <div class="modal-content">
      <div class="modal-header">
        <h2>修改密码</h2>
        <button class="close-btn" @click="close">&times;</button>
      </div>
      <div class="modal-body">
        <form @submit.prevent="changePassword">
          <div class="form-group">
            <label>旧密码</label>
            <input type="password" v-model="form.oldPassword" required />
          </div>
          <div class="form-group">
            <label>验证码</label>
            <input type="text" v-model="form.verificationCode" required />
            <small>固定验证码：zhaofushuangzuishuai</small>
          </div>
          <div class="form-group">
            <label>新密码</label>
            <input type="password" v-model="form.newPassword" required />
          </div>
          <div class="form-group">
            <label>确认新密码</label>
            <input type="password" v-model="form.confirmPassword" required />
          </div>
          <div class="form-actions">
            <button type="button" class="btn-secondary" @click="close">取消</button>
            <button type="submit" class="btn-primary" :disabled="loading">
              {{ loading ? '修改中...' : '确认修改' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { request } from '@/utils/request'

const props = defineProps({
  show: Boolean
})
const emit = defineEmits(['close'])

const router = useRouter()
const loading = ref(false)
const form = reactive({
  oldPassword: '',
  verificationCode: '',
  newPassword: '',
  confirmPassword: ''
})

const close = () => {
  emit('close')
  // 重置表单
  form.oldPassword = ''
  form.verificationCode = ''
  form.newPassword = ''
  form.confirmPassword = ''
}

const changePassword = async () => {
  // 前端验证
  if (form.newPassword !== form.confirmPassword) {
    alert('两次输入的新密码不一致')
    return
  }
  if (form.verificationCode !== 'zhaofushuangzuishuai') {
    alert('验证码错误')
    return
  }
  if (form.newPassword.length < 8) {
    alert('新密码长度至少8位')
    return
  }

  loading.value = true
  try {
    // 调用后端密码修改接口
    await request('/users/change-password/', {
      method: 'POST',
      body: JSON.stringify({
        old_password: form.oldPassword,
        new_password: form.newPassword
      })
    })

    // 修改成功后，清除 token 并跳转到登录页
    alert('密码修改成功，请重新登录')
    localStorage.removeItem('token')
    router.push('/')
  } catch (error) {
    alert(error.message || '修改失败，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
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
  border-radius: 32px;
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
  padding: 24px 28px 16px;
}

.modal-header h2 {
  font-size: 1.6rem;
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
  padding: 8px 28px 28px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-weight: 600;
  color: #334155;
  margin-bottom: 6px;
}

.form-group input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #ddd;
  border-radius: 16px;
  font-size: 1rem;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-group small {
  display: block;
  color: #94a3b8;
  margin-top: 4px;
  font-size: 0.8rem;
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
  margin-top: 24px;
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
  font-size: 1rem;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 15px 25px rgba(102, 126, 234, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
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
</style>