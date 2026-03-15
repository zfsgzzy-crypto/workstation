<template>
  <div class="settings-container">
    <!-- 页面头部：标题居左 -->
    <div class="page-header">
      <h1 class="page-title">
        <i class="fas fa-user-cog"></i> 用户设置
      </h1>
    </div>

    <!-- 基本信息卡片 -->
    <div class="settings-card">
      <!-- 头像 + 用户名行（用户名在左，头像在右） -->
      <div class="profile-row">
        <!-- 用户名区域（靠左） -->
        <div class="username-section">
          <label>用户名</label>
          <div class="username-value">
            <span>{{ profile.username }}</span>
            <i class="fas fa-lock" title="不可修改"></i>
          </div>
          <small>用户名不可更改</small>
        </div>

        <!-- 头像区域（靠右） -->
        <div class="avatar-section">
          <div class="avatar-preview">
            <img :src="profile.avatar || defaultAvatar" alt="头像" />
          </div>
          <button type="button" class="btn-upload" @click="triggerFileInput">
            <i class="fas fa-camera"></i> 更换头像
          </button>
          <input
            type="file"
            ref="fileInput"
            @change="handleFileChange"
            accept="image/*"
            hidden
          />
        </div>
      </div>

      <form @submit.prevent="saveProfile">
        <!-- 昵称 -->
        <div class="form-group">
          <label>昵称</label>
          <input type="text" v-model="profile.nickname" placeholder="请输入昵称" />
        </div>

        <!-- 邮箱 -->
        <div class="form-group">
          <label>邮箱</label>
          <input type="email" v-model="profile.email" placeholder="请输入邮箱" />
        </div>

        <!-- 个人简介 -->
        <div class="form-group">
          <label>个人简介</label>
          <textarea v-model="profile.bio" rows="3" placeholder="介绍一下自己..."></textarea>
        </div>

        <!-- 保存按钮 -->
        <button type="submit" class="btn-primary" :disabled="saving">
          {{ saving ? '保存中...' : '保存基本信息' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { request } from '@/utils/request'

const defaultAvatar = 'https://api.dicebear.com/7.x/avataaars/svg?seed=default'

const profile = reactive({
  username: '',
  email: '',
  nickname: '',
  avatar: '',
  bio: ''
})

const saving = ref(false)
const fileInput = ref(null)

// 加载用户资料
const fetchProfile = async () => {
  try {
    const data = await request('/users/profile/')
    Object.assign(profile, data)
    if (!profile.avatar) profile.avatar = defaultAvatar
  } catch (error) {
    console.error('加载资料失败', error)
    alert('加载资料失败：' + error.message)
  }
}

onMounted(fetchProfile)

// 保存资料
const saveProfile = async () => {
  saving.value = true
  try {
    await request('/users/profile/', {
      method: 'PUT',
      body: JSON.stringify({
        email: profile.email,
        nickname: profile.nickname,
        avatar: profile.avatar,
        bio: profile.bio
      })
    })
    alert('资料更新成功')
  } catch (error) {
    alert('保存失败：' + error.message)
  } finally {
    saving.value = false
  }
}

// 头像文件预览
const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileChange = (e) => {
  const file = e.target.files[0]
  if (file) {
    const reader = new FileReader()
    reader.onload = (e) => {
      profile.avatar = e.target.result // base64 预览
    }
    reader.readAsDataURL(file)
  }
}
</script>

<style scoped>
.settings-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

/* 页面头部 */
.page-header {
  margin-bottom: 24px;
  flex-shrink: 0;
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

/* 卡片 */
.settings-card {
  background: white;
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 头像 + 用户名行：用户名在左，头像在右，间距由 gap 控制 */
.profile-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 32px;
  margin-bottom: 28px;
  flex-wrap: wrap;
}

/* 用户名区域（靠左） */
.username-section {
  flex: 1;
  min-width: 200px;
}

.username-section label {
  font-weight: 600;
  color: #334155;
  margin-bottom: 4px;
  font-size: 0.9rem;
  display: block;
}

.username-value {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 1.2rem;
  font-weight: 500;
  color: #1e293b;
  background: #f8fafc;
  padding: 10px 14px;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
}

.username-value i {
  color: #94a3b8;
  font-size: 1rem;
}

.username-section small {
  color: #64748b;
  margin-top: 6px;
  font-size: 0.8rem;
  display: block;
}

/* 头像区域（靠右） */
.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  flex-shrink: 0;
}

.avatar-preview {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  overflow: hidden;
  border: 3px solid #667eea;
  background: #f1f5f9;
}

.avatar-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.btn-upload {
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 40px;
  padding: 8px 16px;
  font-size: 0.9rem;
  color: #334155;
  cursor: pointer;
  transition: background 0.2s;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.btn-upload:hover {
  background: #e2e8f0;
}

/* 表单组 */
.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-weight: 600;
  color: #334155;
  margin-bottom: 6px;
  font-size: 0.9rem;
}

.form-group input[type="text"],
.form-group input[type="email"],
.form-group textarea {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  font-size: 1rem;
  transition: border-color 0.2s, box-shadow 0.2s;
  font-family: inherit;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-group textarea {
  resize: vertical;
  min-height: 80px;
}

/* 保存按钮 */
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
  font-size: 1rem;
  width: 100%;
  margin-top: 8px;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 15px 25px rgba(102, 126, 234, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 响应式 */
@media (max-width: 768px) {
  .settings-container {
    padding: 16px;
  }
  .settings-card {
    padding: 20px;
  }
  .profile-row {
    flex-direction: column-reverse; /* 小屏幕时头像在上，用户名在下 */
    align-items: center;
    gap: 20px;
  }
  .username-section {
    width: 100%;
  }
}
</style>