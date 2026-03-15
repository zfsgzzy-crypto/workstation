<template>
  <div class="app-wrapper">
    <!-- 左侧菜单栏 -->
    <aside class="sidebar" :class="{ collapsed: isCollapsed }">
      <div class="sidebar-header">
        <div class="logo" v-if="!isCollapsed">
          <i class="fas fa-laptop-code logo-icon"></i>
          <span class="logo-text">个人工作站</span>
        </div>
        <button class="collapse-btn" @click="toggleCollapse" :title="isCollapsed ? '展开菜单' : '折叠菜单'">
          <i :class="isCollapsed ? 'fas fa-chevron-right' : 'fas fa-chevron-left'"></i>
        </button>
      </div>

      <nav class="sidebar-nav">
        <ul>
          <li v-for="item in menuItems" :key="item.path">
            <router-link
              :to="item.path"
              class="nav-link"
              active-class="active"
              :exact="item.exact"
              :title="isCollapsed ? item.name : ''"
            >
              <i :class="item.icon"></i>
              <span class="nav-text" v-if="!isCollapsed">{{ item.name }}</span>
            </router-link>
          </li>
        </ul>
      </nav>

      <div class="sidebar-footer">
        <div class="user-dropdown">
          <button class="user-btn" @click="toggleUserMenu">
            <div class="avatar">
              <img :src="userAvatar" alt="avatar" />
            </div>
            <div class="user-info" v-if="!isCollapsed">
              <span class="user-name">{{ userNickname }}</span>
              <span class="user-role">{{ userRole }}</span>
            </div>
            <i class="fas fa-chevron-down dropdown-icon" v-if="!isCollapsed"></i>
          </button>
          <div class="dropdown-menu" v-show="userMenuOpen">
            <ul>
              <li><a href="#" @click.prevent="goToUserSettings">👤 用户设置</a></li>
              <li><a href="#" @click.prevent="openPasswordModal">🔐 密码设置</a></li>
              <li class="divider"></li>
              <li><a href="#" @click.prevent="logout">🚪 退出登录</a></li>
            </ul>
          </div>
        </div>
      </div>
    </aside>

    <!-- 右侧主内容区 -->
    <main class="main-content">
      <router-view />
    </main>

    <!-- 密码修改弹窗 -->
    <PasswordChangeModal :show="showPasswordModal" @close="closePasswordModal" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import PasswordChangeModal from '@/components/PasswordChangeModal.vue'
import { request } from '@/utils/request'

const router = useRouter()

// 菜单折叠状态
const isCollapsed = ref(false)
const toggleCollapse = () => {
  isCollapsed.value = !isCollapsed.value
}

// 用户下拉菜单
const userMenuOpen = ref(false)
const toggleUserMenu = () => {
  userMenuOpen.value = !userMenuOpen.value
}

// 用户信息
const userAvatar = ref('https://api.dicebear.com/7.x/avataaars/svg?seed=default')
const userNickname = ref('加载中...')
const userRole = ref('普通用户')

// 获取用户资料
const fetchUserProfile = async () => {
  try {
    const data = await request('/users/profile/')
    userNickname.value = data.nickname || data.username
    userAvatar.value = data.avatar || userAvatar.value
  } catch (error) {
    console.error('获取用户信息失败', error)
  }
}

onMounted(fetchUserProfile)

// 菜单项配置（新增代办事项和热点信息）
const menuItems = [
  { path: '/dashboard/home', name: '首页', icon: 'fas fa-home', exact: true },
  { path: '/dashboard/notes', name: '笔记', icon: 'fas fa-note-sticky', exact: false },
  { path: '/dashboard/todos', name: '代办事项', icon: 'fas fa-tasks', exact: false },
  { path: '/dashboard/hot', name: '热点信息', icon: 'fas fa-fire', exact: false },
  { path: '/dashboard/chat', name: '小助手', icon: 'fas fa-robot', exact: false }
]

// 跳转到用户设置
const goToUserSettings = () => {
  userMenuOpen.value = false
  router.push('/dashboard/settings')
}

// 密码修改弹窗
const showPasswordModal = ref(false)
const openPasswordModal = () => {
  userMenuOpen.value = false
  showPasswordModal.value = true
}
const closePasswordModal = () => {
  showPasswordModal.value = false
}

// 退出登录
const logout = () => {
  localStorage.removeItem('token')
  router.push('/')
}
</script>

<style scoped>
.app-wrapper {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
  background: #f0f4fa;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* 左侧菜单栏 */
.sidebar {
  width: 280px;
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-right: 1px solid rgba(255, 255, 255, 0.5);
  box-shadow: 4px 0 25px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  z-index: 100;
}

.sidebar.collapsed {
  width: 90px;
}

/* 头部 */
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 28px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.3);
}

.sidebar.collapsed .sidebar-header {
  justify-content: center;
  padding: 28px 0;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 1.4rem;
  font-weight: 700;
  color: #1e293b;
}

.logo-icon {
  font-size: 2rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.logo-text {
  white-space: nowrap;
  font-size: 1.3rem;
}

/* 折叠按钮 */
.collapse-btn {
  background: rgba(255, 255, 255, 0.5);
  border: none;
  font-size: 1.2rem;
  color: #4a5568;
  cursor: pointer;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  backdrop-filter: blur(5px);
  border: 1px solid rgba(255,255,255,0.5);
  margin-left: 8px;
}

.sidebar.collapsed .collapse-btn {
  margin-left: 0;
}

.collapse-btn:hover {
  background: rgba(255, 255, 255, 0.8);
  color: #667eea;
  transform: scale(1.05);
}

/* 导航菜单 */
.sidebar-nav {
  flex: 1;
  padding: 24px 0;
}

.sidebar-nav ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-link {
  display: flex;
  align-items: center;
  padding: 14px 24px;
  margin: 6px 16px;
  border-radius: 16px;
  color: #334155;
  text-decoration: none;
  transition: all 0.2s;
  white-space: nowrap;
  font-weight: 500;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid transparent;
}

.nav-link i {
  font-size: 1.3rem;
  width: 28px;
  text-align: center;
  margin-right: 16px;
  color: #4a5568;
}

.nav-link .nav-text {
  font-size: 1rem;
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.6);
  color: #1e293b;
  border-color: rgba(255,255,255,0.8);
  transform: translateX(4px);
}

.nav-link.active {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
  border-color: transparent;
}

.nav-link.active i {
  color: white;
}

.sidebar.collapsed .nav-link {
  padding: 14px 0;
  margin: 6px 16px;
  justify-content: center;
}

.sidebar.collapsed .nav-link i {
  margin-right: 0;
  font-size: 1.5rem;
}

/* 底部用户区域 */
.sidebar-footer {
  padding: 20px 16px 28px;
  border-top: 1px solid rgba(255, 255, 255, 0.3);
  position: relative;
}

.user-btn {
  display: flex;
  align-items: center;
  width: 100%;
  background: rgba(255, 255, 255, 0.3);
  border: 1px solid rgba(255,255,255,0.6);
  cursor: pointer;
  padding: 12px;
  border-radius: 24px;
  transition: all 0.2s;
  backdrop-filter: blur(5px);
}

.user-btn:hover {
  background: rgba(255, 255, 255, 0.5);
  border-color: white;
}

.avatar {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  overflow: hidden;
  margin-right: 12px;
  border: 2px solid #667eea;
  flex-shrink: 0;
}

.avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.user-info {
  flex: 1;
  text-align: left;
  white-space: nowrap;
  overflow: hidden;
}

.user-name {
  display: block;
  font-weight: 600;
  color: #1e293b;
  font-size: 0.95rem;
}

.user-role {
  display: block;
  font-size: 0.7rem;
  color: #64748b;
  margin-top: 2px;
}

.dropdown-icon {
  color: #64748b;
  font-size: 0.9rem;
  margin-left: 8px;
  transition: transform 0.2s;
}

.user-btn:hover .dropdown-icon {
  transform: rotate(180deg);
}

/* 下拉菜单 */
.dropdown-menu {
  position: absolute;
  bottom: 90px;
  left: 16px;
  right: 16px;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
  padding: 12px 0;
  z-index: 200;
  border: 1px solid rgba(255, 255, 255, 0.9);
  animation: fadeIn 0.2s ease;
}

.sidebar.collapsed .dropdown-menu {
  width: 200px;
  left: 100px;
  bottom: 20px;
  position: absolute;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.dropdown-menu ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.dropdown-menu li a {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  color: #1e293b;
  text-decoration: none;
  transition: background 0.2s;
  font-weight: 500;
}

.dropdown-menu li a:hover {
  background: rgba(102, 126, 234, 0.1);
  color: #667eea;
}

.dropdown-menu .divider {
  height: 1px;
  background: rgba(0, 0, 0, 0.1);
  margin: 8px 0;
}

/* 右侧主内容 */
.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px 32px;
  transition: margin-left 0.3s ease;
  background: transparent;
}

/* 响应式 */
@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    z-index: 200;
  }
  .main-content {
    margin-left: 0;
    padding: 16px;
  }
  .collapse-float-btn {
    display: none;
  }
}
</style>