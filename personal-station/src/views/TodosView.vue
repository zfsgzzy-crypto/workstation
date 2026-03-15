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
      <!-- 左侧区域：日历 + 超时任务 -->
      <div class="left-panel">
        <!-- 日历卡片 -->
        <el-card class="calendar-card" shadow="never" :body-style="{ padding: '20px' }">
          <!-- 自定义日历头部：导航和星期 -->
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

          <!-- 星期标题：周一至周日 -->
          <div class="calendar-weekdays">
            <span v-for="day in weekdays" :key="day">{{ day }}</span>
          </div>

          <!-- 手动生成的日历网格，使用唯一且稳定的 key -->
          <div class="calendar-grid">
            <div
              v-for="(day, index) in calendarDays"
              :key="day.dateStr + '-' + index"  
              class="calendar-day"
              :class="{
                'other-month': !day.isCurrentMonth,
                'today': day.isToday,
                'selected': selectedDate === day.dateStr
              }"
              @click="selectDate(day.dateStr)"
            >
              <span class="day-number">{{ day.day }}</span>
              <span
                v-if="day.todoCount > 0"
                class="todo-dot"
              >{{ day.todoCount }}</span>
            </div>
          </div>
        </el-card>

        <!-- 超时任务区域（无卡片背景） -->
        <div class="overdue-section">
          <div class="overdue-header">
            <h3><i class="fas fa-exclamation-triangle" style="color: #ef4444; margin-right: 8px;"></i>超时任务</h3>
            <span class="overdue-count">{{ overdueTodos.length }}</span>
          </div>
          <div class="overdue-list-wrapper">
            <div v-if="overdueTodos.length === 0" class="empty-overdue">
              <el-empty description="暂无超时任务" />
            </div>
            <div v-else class="overdue-list">
              <div
                v-for="todo in overdueTodos"
                :key="todo.id"
                class="overdue-item"
                :class="{ completed: todo.completed }"
              >
                <el-checkbox v-model="todo.completed" @change="toggleComplete(todo)" size="large" />
                <div class="todo-content" @click="openEditModal(todo)">
                  <div class="todo-title">{{ todo.title }}</div>
                  <div class="todo-meta">
                    <span class="todo-date">
                      <el-icon><Calendar /></el-icon>
                      {{ formatDisplayDate(todo.date) }}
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
                <el-button text :icon="Delete" class="delete-btn" @click="handleDelete(todo)" />
              </div>
            </div>
          </div>
        </div>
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
              <el-button text :icon="Delete" class="delete-btn" @click="handleDelete(todo)" />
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
      @close="closeModal"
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
import { ref, reactive, computed, onMounted, nextTick } from 'vue'
import { request } from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, ArrowLeft, ArrowRight, Delete, Clock, Calendar } from '@element-plus/icons-vue'

const STORAGE_KEY = 'workstation_todos_cache'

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

const todos = ref([])
const loading = ref(false)
const selectedDate = ref('')
const showModal = ref(false)
const modalMode = ref('add')
const editingTodo = reactive({ ...defaultTodo })
const currentFilter = ref('all')
const currentDate = ref(new Date())

const weekdays = ['一', '二', '三', '四', '五', '六', '日']

const currentYear = computed(() => currentDate.value.getFullYear())
const currentMonth = computed(() => currentDate.value.getMonth())

const toDateStr = (date) => {
  const y = date.getFullYear()
  const m = String(date.getMonth() + 1).padStart(2, '0')
  const d = String(date.getDate()).padStart(2, '0')
  return `${y}-${m}-${d}`
}

const formatDisplayDate = (dateStr) => {
  if (!dateStr) return ''
  return dateStr.replace(/-/g, '/')
}

const calendarDays = computed(() => {
  const year = currentYear.value
  const month = currentMonth.value
  const firstDay = new Date(year, month, 1)
  let firstDayWeek = firstDay.getDay()
  firstDayWeek = firstDayWeek === 0 ? 7 : firstDayWeek

  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const daysInPrevMonth = new Date(year, month, 0).getDate()
  const prevMonthDays = firstDayWeek - 1

  const days = []
  for (let i = prevMonthDays; i > 0; i--) {
    const day = daysInPrevMonth - i + 1
    const dateStr = toDateStr(new Date(year, month - 1, day))
    days.push({
      day,
      isCurrentMonth: false,
      dateStr,
      todoCount: getUndoneCount(dateStr)
    })
  }
  for (let i = 1; i <= daysInMonth; i++) {
    const dateStr = toDateStr(new Date(year, month, i))
    const isToday =
      new Date().getFullYear() === year &&
      new Date().getMonth() === month &&
      new Date().getDate() === i
    days.push({
      day: i,
      isCurrentMonth: true,
      isToday,
      dateStr,
      todoCount: getUndoneCount(dateStr)
    })
  }
  const remaining = 42 - days.length
  for (let i = 1; i <= remaining; i++) {
    const dateStr = toDateStr(new Date(year, month + 1, i))
    days.push({
      day: i,
      isCurrentMonth: false,
      dateStr,
      todoCount: getUndoneCount(dateStr)
    })
  }
  return days
})

const getUndoneCount = (dateStr) => {
  return todos.value.filter(t => t.date === dateStr && !t.completed).length
}

const selectedDateDisplay = computed(() => {
  if (!selectedDate.value) return ''
  const [y, m, d] = selectedDate.value.split('-')
  return `${y}年${parseInt(m)}月${parseInt(d)}日`
})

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

const overdueTodos = computed(() => {
  const today = new Date().toISOString().split('T')[0]
  return todos.value
    .filter(t => !t.completed && t.date < today)
    .sort((a, b) => a.date.localeCompare(b.date) || (a.time || '').localeCompare(b.time || ''))
})

const categoryTagType = (cat) => {
  const map = {
    '工作': 'primary',
    '生活': 'success',
    '学习': 'warning',
    '其他': 'info'
  }
  return map[cat] || 'info'
}

const formatTime = (timeStr) => timeStr ? timeStr.substring(0, 5) : ''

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
  if (!selectedDate.value) {
    selectedDate.value = new Date().toISOString().split('T')[0]
  }
})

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

const selectDate = (dateStr) => {
  selectedDate.value = dateStr
}

const openAddModal = () => {
  modalMode.value = 'add'
  Object.assign(editingTodo, defaultTodo, { date: selectedDate.value })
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

const toggleComplete = async (todo) => {
  try {
    await request(`/todos/todos/${todo.id}/`, {
      method: 'PATCH',
      body: JSON.stringify({ completed: todo.completed })
    })
  } catch (error) {
    todo.completed = !todo.completed
    ElMessage.error('更新失败：' + error.message)
  }
}

const handleDelete = (todo) => {
  ElMessageBox.confirm('确定删除该代办吗？', '提示', {
    confirmButtonText: '删除',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    deleteTodo(todo)
  }).catch(() => {})
}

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

.left-panel {
  flex: 0 0 380px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
  min-height: 0;
}

.calendar-card {
  border-radius: 24px;
  background: white;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03) !important;
  flex-shrink: 0;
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

.calendar-weekdays {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  text-align: center;
  font-weight: 500;
  color: #64748b;
  font-size: 0.9rem;
  padding: 8px 0;
  margin-bottom: 4px;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 4px;
  padding: 0;
}

.calendar-day {
  background: #f8fafc;
  border-radius: 12px;
  transition: background 0.2s;
  aspect-ratio: 1 / 1;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  cursor: pointer;
  color: #1e293b;
}

.calendar-day.other-month {
  background: transparent;
  color: #94a3b8;
}

.calendar-day.today {
  background: #e0f2fe;
  color: #0369a1;
  font-weight: 600;
}

.calendar-day.selected {
  background: #667eea;
  color: white;
  box-shadow: 0 4px 10px rgba(102, 126, 234, 0.3);
}

.calendar-day:hover {
  background: #e2e8f0;
}

.day-number {
  font-size: 0.9rem;
  line-height: 1;
  position: relative;
  display: inline-block;
}

.todo-dot {
  position: absolute;
  top: -6px;
  right: -6px;
  background: #ef4444;
  color: white;
  font-size: 0.6rem;
  font-weight: 600;
  min-width: 14px;
  height: 14px;
  border-radius: 7px;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 3px;
  box-sizing: border-box;
  line-height: 1;
}

.overdue-section {
  background: white;
  border-radius: 24px;
  padding: 16px 20px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.overdue-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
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
  scrollbar-width: none;
  -ms-overflow-style: none;
}

.overdue-list-wrapper::-webkit-scrollbar {
  display: none;
}

.overdue-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.overdue-item {
  display: flex;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.2s;
}

.overdue-item:hover {
  background: #f9fafb;
}

.overdue-item.completed .todo-title {
  text-decoration: line-through;
  color: #94a3b8;
}

.overdue-item .todo-content {
  flex: 1;
  margin-left: 12px;
  cursor: pointer;
}

.overdue-item .todo-title {
  font-size: 1rem;
  font-weight: 500;
  color: #1e293b;
  margin-bottom: 4px;
}

.overdue-item .todo-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 0.8rem;
  color: #64748b;
  flex-wrap: wrap;
}

.overdue-item .todo-meta .el-icon {
  margin-right: 2px;
  vertical-align: middle;
}

.overdue-item .delete-btn {
  color: #94a3b8;
}

.overdue-item .delete-btn:hover {
  color: #ef4444;
}

.empty-overdue {
  padding: 20px 0;
}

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

.todo-item.priority-high {
  border-left: 4px solid #ef4444;
}
.todo-item.priority-medium {
  border-left: 4px solid #f59e0b;
}
.todo-item.priority-low {
  border-left: 4px solid #10b981;
}

.empty-list {
  padding: 40px 0;
}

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