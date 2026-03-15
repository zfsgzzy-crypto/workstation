import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import MainLayout from '../layouts/MainLayout.vue'
import HomeView from '../views/HomeView.vue'
import NotesView from '../views/NotesView.vue'
import NoteEditor from '../views/NoteEditor.vue'  // 新建编辑器组件
import SettingsView from '../views/SettingsView.vue'
import ChatView from '../views/ChatView.vue'
import TodosView from '../views/TodosView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'login',
      component: LoginView
    },
    {
      path: '/dashboard',
      component: MainLayout,
      children: [
        {
          path: 'home',
          name: 'home',
          component: HomeView
        },
        {
          path: 'notes',
          component: NotesView,
          children: [
            {
              path: '', // 空路径表示笔记列表
              name: 'notes-list',
              component: () => import('../components/NoteList.vue') // 我们将把列表拆分成独立组件
            },
            {
              path: 'new',
              name: 'note-new',
              component: NoteEditor
            },
            {
              path: ':id',
              name: 'note-edit',
              component: NoteEditor
            }
          ]
        },
        {
          path: 'settings',
          name: 'settings',
          component: SettingsView
        },
        {
          path: 'chat',
          name: 'chat',
          component: ChatView
        },
        {
          path: 'todos',
          name: 'todos',
          component: TodosView
        }
      ]
    }
  ]
})

// 路由守卫（保持不变）
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.path !== '/' && !token) {
    next('/')
  } else {
    next()
  }
})

export default router