<template>
  <div class="todos-container">
    <!-- 页面标题与新增按钮 -->
    <div class="page-header">
      <h1 class="page-title">
        <i class="fas fa-tasks"></i> 代办事项
      </h1>
      <el-button type="primary" @click="openAddModal" :icon="Plus" class="btn-gradient">
        新增代办
      </el-button>
    </div>

    <div class="todos-content">
      <!-- 左侧面板：日历 + 超时任务 -->
      <div class="left-panel">
        <!-- 日历卡片 -->
        <el-card class="calendar-card" shadow="never" :body-style="{ padding: '20px' }">
          <div class="calendar-header">
            <div class="calendar-nav">
              <el-button text @click="prevMonth" class="nav-btn">
                <el-icon><ArrowLeft /></el-icon>
              </el-button>
              <span class="current-month">{{ currentYear }}年{{ currentMonth + 1 }}月</span>
              <el-button text @click="nextMonth" class="nav-btn">
                <el-icon><ArrowRight /></el-icon>
              </el-button>
            </div>
            <el-button @click="goToday" class="btn-today" size="small">今天</el-button>
          </div>

          <el-calendar v-model="currentDate" class="custom-calendar">
            <template #header>
              <!-- 隐藏默认头部 -->
            </template>
            <template #date-cell="{ data }">
              <div class="calendar-day-cell" @click="selectDate(data.day)">
                <span class="day-number">{{ data.day.split('-')[2] }}</span>
                <!-- 只显示未完成代办数量，用小圆点角标 -->
                <el-badge
                  v-if="getUndoneCount(data.day) > 0"
                  :value="getUndoneCount(data.day)"
                  class="todo-badge"
                />
              </div>
            </template>
          </el-calendar>
        </el-card>

        <!-- 超时任务卡片 -->
        <el-card class="overdue-card" shadow="never" :body-style="{ padding: '0' }">
          <template #header>
            <div class="overdue-header">
              <h3><i class="fas fa-exclamation-triangle" style="color: #ef4444; margin-right: 8px;"></i>超时任务</h3>
              <span class="overdue-count">{{ overdueTodos.length }}</span>
            </div>
          </template>
          <div class="overdue-list-wrapper">
            <div v-if="overdueTodos.length === 0" class="empty-overdue">
              <el-empty description="暂无超时任务" />
            </div>
            <div v-else class="overdue-list">
              <div
                v-for="todo in overdueTodos"
                :key="todo.id"
                class="todo-item overdue-item"
                :class="{
                  completed: todo.completed,
                  [`priority-${todo.priority}`]: true
                }"
              >
                <el-checkbox v-model="todo.completed" @change="toggleComplete(todo)" size="large" />
                <div class="todo-content" @click="openEditModal(todo)">
                  <div class="todo-title">{{ todo.title }}</div>
                  <div class="todo-meta">
                    <span class="todo-date">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDate(todo.date) }}
                    </span>
                    <span v-if="todo.time" class="todo-time">
                      <el-icon><Clock /></el-icon>
                      {{ formatTime(todo.time) }}
                    </span>
                    <el-tag :type="categoryTagType(todo.category)" size="small">
                      {{ todo.category || '其他' }}
                    </el-tag>
                  </div>
                </div>
                <el-popconfirm
                  title="确定删除该代办吗？"
                  confirm-button-text="删除"
                  cancel-button-text="取消"
                  @confirm="deleteTodo(todo)"
                >
                  <template #reference>
                    <el-button text :icon="Delete" class="delete-btn" />
                  </template>
                </el-popconfirm>
              </div>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 右侧代办列表卡片 -->
      <el-card class="todos-list-card" shadow="never" :body-style="{ padding: '20px' }">
        <template #header>
          <div class="list-header">
            <h2>{{ selectedDateDisplay }} 的代办</h2>
            <el-radio-group v-model="currentFilter" size="small">
              <el-radio-button label="all">全部</el-radio-button>
              <el-radio-button label="pending">未完成</el-radio-button>
              <el-radio-button label="completed">已完成</el-radio-button>
            </el-radio-group>
          </div>
        </template>

        <div v-loading="loading" class="todos-list-wrapper">
          <div v-if="filteredTodos.length === 0" class="empty-list">
            <el-empty description="今天还没有代办，点击“新增代办”添加吧" />
          </div>
          <div v-else class="todos-list">
            <div
              v-for="todo in filteredTodos"
              :key="todo.id"
              class="todo-item"
              :class="{
                completed: todo.completed,
                [`priority-${todo.priority}`]: true
              }"
            >
              <el-checkbox v-model="todo.completed" @change="toggleComplete(todo)" size="large" />
              <div class="todo-content" @click="openEditModal(todo)">
                <div class="todo-title">{{ todo.title }}</div>
                <div class="todo-meta">
                  <span v-if="todo.time" class="todo-time">
                    <el-icon><Clock /></el-icon>
                    {{ formatTime(todo.time) }}
                  </span>
                  <el-tag :type="categoryTagType(todo.category)" size="small">
                    {{ todo.category || '其他' }}
                  </el-tag>
                </div>
              </div>
              <el-popconfirm
                title="确定删除该代办吗？"
                confirm-button-text="删除"
                cancel-button-text="取消"
                @confirm="deleteTodo(todo)"
              >
                <template #reference>
                  <el-button text :icon="Delete" class="delete-btn" />
                </template>
              </el-popconfirm>
            </div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 新增/编辑代办弹窗 -->
    <el-dialog
      v-model="showModal"
      :title="modalMode === 'add' ? '新增代办' : '编辑代办'"
      width="500px"
      destroy-on-close
    >
      <el-form :model="editingTodo" label-width="60px">
        <el-form-item label="标题" required>
          <el-input v-model="editingTodo.title" placeholder="请输入标题" />
        </el-form-item>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="日期" required>
              <el-date-picker
                v-model="editingTodo.date"
                type="date"
                placeholder="选择日期"
                value-format="YYYY-MM-DD"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="时间">
              <el-time-picker
                v-model="editingTodo.time"
                placeholder="选择时间"
                value-format="HH:mm"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述">
          <el-input
            v-model="editingTodo.description"
            type="textarea"
            :rows="2"
            placeholder="请输入描述"
          />
        </el-form-item>
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="editingTodo.priority" placeholder="选择优先级" style="width: 100%">
                <el-option label="高" value="high" />
                <el-option label="中" value="medium" />
                <el-option label="低" value="low" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="分类">
              <el-select v-model="editingTodo.category" placeholder="选择分类" style="width: 100%">
                <el-option label="工作" value="工作" />
                <el-option label="生活" value="生活" />
                <el-option label="学习" value="学习" />
                <el-option label="其他" value="其他" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="closeModal">取消</el-button>
          <el-button type="primary" @click="saveTodo">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { request } from '@/utils/request'
import { ElMessage } from 'element-plus'
import { Plus, ArrowLeft, ArrowRight, Delete, Clock, Calendar } from '@element-plus/icons-vue'

const STORAGE_KEY = 'workstation_todos_cache'

// 默认代办结构
const defaultTodo = {
  id: null,
  title: '',
  date: '',
  time: '',
  description: '',
  priority: 'medium',
  category: '其他',
  completed: false
}

// 状态
const todos = ref([])
const loading = ref(false)
const selectedDate = ref('')
const showModal = ref(false)
const modalMode = ref('add')
const editingTodo = reactive({ ...defaultTodo })
const currentFilter = ref('all')
const currentDate = ref(new Date())

// 计算年月
const currentYear = computed(() => currentDate.value.getFullYear())
const currentMonth = computed(() => currentDate.value.getMonth())

// 获取某天未完成的代办数量（用于日历角标）
const getUndoneCount = (dateStr) => {
  return todos.value.filter(t => t.date === dateStr && !t.completed).length
}

// 选中的日期显示
const selectedDateDisplay = computed(() => {
  if (!selectedDate.value) return ''
  const [y, m, d] = selectedDate.value.split('-')
  return `${y}年${parseInt(m)}月${parseInt(d)}日`
})

// 右侧列表按日期过滤
const filteredTodos = computed(() => {
  let filtered = todos.value.filter(t => t.date === selectedDate.value)
  if (currentFilter.value === 'pending') {
    filtered = filtered.filter(t => !t.completed)
  } else if (currentFilter.value === 'completed') {
    filtered = filtered.filter(t => t.completed)
  }
  return filtered.sort((a, b) => {
    if (a.completed !== b.completed) return a.completed ? 1 : -1
    if (a.time && b.time) return a.time.localeCompare(b.time)
    return 0
  })
})

// 超时任务：未完成且日期小于今天
const overdueTodos = computed(() => {
  const today = new Date().toISOString().split('T')[0] // 格式 YYYY-MM-DD
  return todos.value
    .filter(t => !t.completed && t.date < today)
    .sort((a, b) => a.date.localeCompare(b.date) || (a.time || '').localeCompare(b.time || ''))
})

// 分类对应的标签类型
const categoryTagType = (cat) => {
  const map = {
    '工作': 'primary',
    '生活': 'success',
    '学习': 'warning',
    '其他': 'info'
  }
  return map[cat] || 'info'
}

// 时间格式化
const formatTime = (timeStr) => {
  if (!timeStr) return ''
  return timeStr.substring(0, 5)
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const [y, m, d] = dateStr.split('-')
  return `${y}/${m}/${d}`
}

// 数据加载
const fetchTodos = async () => {
  loading.value = true
  try {
    const data = await request('/todos/todos/')
    todos.value = data
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data))
  } catch (error) {
    console.error('获取代办失败', error)
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      todos.value = JSON.parse(cached)
      ElMessage.warning('使用本地缓存数据')
    } else {
      ElMessage.error('加载失败')
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchTodos()
  // 默认选中今天
  if (!selectedDate.value) {
    selectedDate.value = new Date().toISOString().split('T')[0]
  }
})

// 日历导航
const prevMonth = () => {
  currentDate.value = new Date(currentYear.value, currentMonth.value - 1, 1)
}
const nextMonth = () => {
  currentDate.value = new Date(currentYear.value, currentMonth.value + 1, 1)
}
const goToday = () => {
  currentDate.value = new Date()
  selectedDate.value = new Date().toISOString().split('T')[0]
}

// 选择日期
const selectDate = (dateStr) => {
  selectedDate.value = dateStr
}

// 新增代办
const openAddModal = () => {
  modalMode.value = 'add'
  Object.assign(editingTodo, defaultTodo, { id: null, date: selectedDate.value })
  showModal.value = true
}

const openEditModal = (todo) => {
  modalMode.value = 'edit'
  Object.assign(editingTodo, todo)
  showModal.value = true
}

const closeModal = () => {
  showModal.value = false
  Object.assign(editingTodo, defaultTodo)
}

const saveTodo = async () => {
  if (!editingTodo.title) {
    ElMessage.warning('标题不能为空')
    return
  }
  if (!editingTodo.date) {
    ElMessage.warning('日期不能为空')
    return
  }
  try {
    if (modalMode.value === 'add') {
      const newTodo = await request('/todos/todos/', {
        method: 'POST',
        body: JSON.stringify(editingTodo)
      })
      todos.value.push(newTodo)
      ElMessage.success('添加成功')
    } else {
      const updated = await request(`/todos/todos/${editingTodo.id}/`, {
        method: 'PUT',
        body: JSON.stringify(editingTodo)
      })
      const index = todos.value.findIndex(t => t.id === editingTodo.id)
      if (index !== -1) {
        todos.value[index] = updated
      }
      ElMessage.success('更新成功')
    }
    closeModal()
  } catch (error) {
    ElMessage.error('保存失败：' + error.message)
  }
}

// 切换完成状态
const toggleComplete = async (todo) => {
  try {
    await request(`/todos/todos/${todo.id}/`, {
      method: 'PATCH',
      body: JSON.stringify({ completed: todo.completed })
    })
  } catch (error) {
    todo.completed = !todo.completed // 回滚
    ElMessage.error('更新失败：' + error.message)
  }
}

// 删除代办
const deleteTodo = async (todo) => {
  try {
    await request(`/todos/todos/${todo.id}/`, { method: 'DELETE' })
    todos.value = todos.value.filter(t => t.id !== todo.id)
    ElMessage.success('删除成功')
  } catch (error) {
    ElMessage.error('删除失败：' + error.message)
  }
}
</script>

<style scoped>
.todos-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.page-header {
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

.btn-gradient {
  background: linear-gradient(145deg, #667eea, #5b67d8);
  border: none;
  border-radius: 40px;
  padding: 12px 28px;
  color: white;
  font-weight: 600;
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
  transition: all 0.2s;
}

.btn-gradient:hover {
  transform: translateY(-2px);
  box-shadow: 0 15px 25px rgba(102, 126, 234, 0.4);
}

.todos-content {
  display: flex;
  gap: 24px;
  flex: 1;
  min-height: 0;
}

/* 左侧面板 */
.left-panel {
  flex: 0 0 380px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: 0;
}

/* 日历卡片 */
.calendar-card {
  border-radius: 24px;
  background: white;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03) !important;
  flex-shrink: 0; /* 防止被压缩，高度由内容决定 */
}

.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 0 8px;
}

.calendar-nav {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #f1f5f9;
  color: #64748b;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}

.nav-btn:hover {
  background: #e2e8f0;
  color: #667eea;
}

.current-month {
  font-size: 1.2rem;
  font-weight: 600;
  color: #1e293b;
  min-width: 110px;
  text-align: center;
}

.btn-today {
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 30px;
  padding: 6px 16px;
  font-size: 0.9rem;
  color: #334155;
  transition: background 0.2s;
}

.btn-today:hover {
  background: #e2e8f0;
}

/* 自定义日历样式 */
.custom-calendar :deep(.el-calendar) {
  --el-calendar-border: none;
}

.custom-calendar :deep(.el-calendar__header) {
  display: none;
}

.custom-calendar :deep(.el-calendar__body) {
  padding: 0;
}

.custom-calendar :deep(.el-calendar-table) {
  border-collapse: separate;
  border-spacing: 4px;
  width: 100%;
}

.custom-calendar :deep(.el-calendar-table td) {
  border: none;
  padding: 0;
  background: #f8fafc;
  border-radius: 12px;
  transition: background 0.2s;
  aspect-ratio: 1 / 1; /* 确保正方形 */
  height: auto;        /* 重置高度 */
  width: auto;         /* 宽度自适应，由表格列决定 */
}

.custom-calendar :deep(.el-calendar-table td.is-selected) {
  background: #667eea;
  color: white;
}

.custom-calendar :deep(.el-calendar-table td.is-today) {
  background: #e0f2fe;
  color: #0369a1;
  font-weight: 600;
}

.custom-calendar :deep(.el-calendar-table td:hover) {
  background: #e2e8f0;
}

.calendar-day-cell {
  height: 100%;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center; /* 垂直居中 */
  position: relative;
  cursor: pointer;
}

.day-number {
  font-size: 0.9rem;
  color: inherit;
  line-height: 1; /* 确保不额外撑高 */
}

.todo-badge {
  position: absolute;
  top: 4px;
  right: 4px;
  transform: scale(0.7);
}

/* 超时任务卡片 */
.overdue-card {
  border-radius: 24px;
  background: white;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03) !important;
  flex: 1; /* 占据剩余高度 */
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.overdue-card :deep(.el-card__header) {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.overdue-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.overdue-header h3 {
  font-size: 1.1rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  display: flex;
  align-items: center;
}

.overdue-count {
  background: #fee2e2;
  color: #ef4444;
  font-size: 0.85rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 30px;
}

.overdue-list-wrapper {
  flex: 1;
  overflow-y: auto;
  padding: 0 16px 16px 16px;
  scrollbar-width: none; /* Firefox */
  -ms-overflow-style: none; /* IE/Edge */
}

.overdue-list-wrapper::-webkit-scrollbar {
  display: none; /* Chrome/Safari */
}

.overdue-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.empty-overdue {
  padding: 20px 0;
}

/* 右侧代办列表卡片 */
.todos-list-card {
  flex: 1;
  border-radius: 24px;
  background: white;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03) !important;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.list-header h2 {
  font-size: 1.3rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
}

.todos-list-wrapper {
  flex: 1;
  overflow-y: auto;
  padding-right: 4px;
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.todos-list-wrapper::-webkit-scrollbar {
  display: none;
}

.todos-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 公共代办条目样式 */
.todo-item {
  display: flex;
  align-items: center;
  padding: 12px 16px;
  background: #f9fafb;
  border-radius: 16px;
  transition: background 0.2s;
}

.todo-item:hover {
  background: #f1f5f9;
}

.todo-item.completed .todo-title {
  text-decoration: line-through;
  color: #94a3b8;
}

.todo-content {
  flex: 1;
  margin-left: 12px;
  cursor: pointer;
}

.todo-title {
  font-size: 1rem;
  font-weight: 500;
  color: #1e293b;
  margin-bottom: 4px;
}

.todo-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.8rem;
  color: #64748b;
  flex-wrap: wrap;
}

.todo-meta .el-icon {
  margin-right: 2px;
  vertical-align: middle;
}

.delete-btn {
  color: #94a3b8;
}

.delete-btn:hover {
  color: #ef4444;
}

/* 优先级左侧边框 */
.todo-item.priority-high {
  border-left: 4px solid #ef4444;
}
.todo-item.priority-medium {
  border-left: 4px solid #f59e0b;
}
.todo-item.priority-low {
  border-left: 4px solid #10b981;
}

/* 空状态 */
.empty-list, .empty-overdue {
  padding: 40px 0;
}

/* 响应式 */
@media (max-width: 768px) {
  .todos-content {
    flex-direction: column;
  }
  .left-panel {
    flex: none;
    width: 100%;
  }
}
</style>