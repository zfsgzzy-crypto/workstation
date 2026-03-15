<template>
  <div class="home">
    <!-- 页面头部：标题居左 -->
    <div class="page-header">
      <h1 class="page-title">
        <i class="fas fa-home"></i> 工作站
      </h1>
    </div>

    <!-- 待办事项卡片 -->
    <section class="todo-section">
      <div class="section-header">
        <h2><i class="fas fa-tasks"></i> 今日待办</h2>
        <span class="todo-count">{{ todos.length }} 项任务</span>
      </div>
      <div class="todo-list">
        <div
          v-for="todo in todos"
          :key="todo.id"
          class="todo-item"
          :class="{ completed: todo.completed }"
        >
          <input
            type="checkbox"
            :checked="todo.completed"
            @change="toggleTodo(todo)"
          />
          <span class="todo-text">{{ todo.text }}</span>
          <span class="todo-priority" :class="todo.priority">{{ todo.priority }}</span>
        </div>
      </div>
    </section>

    <!-- 本周任务小结图表区域 -->
    <section class="stats-section">
      <h2><i class="fas fa-chart-line"></i> 本周任务小结</h2>
      <div class="charts-grid">
        <!-- 柱状图：每日任务数 -->
        <div class="chart-card">
          <h3>每日任务</h3>
          <div class="bar-chart">
            <div
              v-for="(item, index) in weeklyData"
              :key="index"
              class="bar-item"
            >
              <div class="bar-label">{{ item.day }}</div>
              <div class="bar-container">
                <div
                  class="bar-fill"
                  :style="{ height: item.count * 10 + 'px', maxHeight: '100px' }"
                ></div>
              </div>
              <div class="bar-value">{{ item.count }}</div>
            </div>
          </div>
        </div>

        <!-- 环形进度图：任务完成比例 -->
        <div class="chart-card">
          <h3>完成进度</h3>
          <div class="progress-circle">
            <svg viewBox="0 0 36 36" class="circular-chart">
              <path
                class="circle-bg"
                d="M18 2.0845
                  a 15.9155 15.9155 0 0 1 0 31.831
                  a 15.9155 15.9155 0 0 1 0 -31.831"
                fill="none"
                stroke="#eee"
                stroke-width="3"
              />
              <path
                class="circle"
                :stroke-dasharray="`${completionPercent}, 100`"
                d="M18 2.0845
                  a 15.9155 15.9155 0 0 1 0 31.831
                  a 15.9155 15.9155 0 0 1 0 -31.831"
                fill="none"
                :stroke="completionColor"
                stroke-width="3"
                stroke-linecap="round"
              />
              <text x="18" y="20.35" class="percentage">{{ completionPercent }}%</text>
            </svg>
          </div>
          <p>已完成 {{ completedCount }}/{{ totalTasks }} 任务</p>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

// 模拟待办数据
const todos = ref([
  { id: 1, text: '完成登录页面美化', completed: false, priority: '高' },
  { id: 2, text: '设计左侧菜单栏', completed: true, priority: '中' },
  { id: 3, text: '实现笔记功能', completed: false, priority: '低' },
  { id: 4, text: '部署后端到阿里云', completed: false, priority: '高' }
])

const toggleTodo = (todo) => {
  todo.completed = !todo.completed
}

// 本周每日任务数据模拟
const weeklyData = ref([
  { day: '周一', count: 3 },
  { day: '周二', count: 5 },
  { day: '周三', count: 2 },
  { day: '周四', count: 4 },
  { day: '周五', count: 6 },
  { day: '周六', count: 1 },
  { day: '周日', count: 2 }
])

// 完成进度
const totalTasks = computed(() => todos.value.length)
const completedCount = computed(() => todos.value.filter(t => t.completed).length)
const completionPercent = computed(() => 
  totalTasks.value ? Math.round((completedCount.value / totalTasks.value) * 100) : 0
)
const completionColor = computed(() => {
  if (completionPercent.value < 30) return '#ef4444'
  if (completionPercent.value < 70) return '#f59e0b'
  return '#10b981'
})
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

/* 页面头部：标题居左 */
.page-header {
  margin-bottom: 32px;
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

/* 卡片通用样式 */
section {
  background: white;
  border-radius: 24px;
  padding: 28px;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.03);
  margin-bottom: 28px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2,
.stats-section h2 {
  font-size: 1.4rem;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-header h2 i,
.stats-section h2 i {
  color: #667eea;
  font-size: 1.3rem;
}

.todo-count {
  background: #f1f5f9;
  padding: 4px 12px;
  border-radius: 30px;
  font-size: 0.9rem;
  color: #64748b;
}

.todo-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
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

.todo-item.completed .todo-text {
  text-decoration: line-through;
  color: #94a3b8;
}

.todo-item input[type="checkbox"] {
  margin-right: 12px;
  width: 20px;
  height: 20px;
  cursor: pointer;
  accent-color: #667eea;
}

.todo-text {
  flex: 1;
  font-size: 1rem;
  color: #1e293b;
}

.todo-priority {
  font-size: 0.75rem;
  padding: 2px 10px;
  border-radius: 30px;
  font-weight: 500;
}

.todo-priority.高 {
  background: #fee2e2;
  color: #b91c1c;
}

.todo-priority.中 {
  background: #fef3c7;
  color: #b45309;
}

.todo-priority.低 {
  background: #e0f2fe;
  color: #0369a1;
}

.stats-section h2 {
  margin-bottom: 24px;
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.chart-card {
  background: #f9fafb;
  border-radius: 20px;
  padding: 20px;
  text-align: center;
}

.chart-card h3 {
  font-size: 1.1rem;
  color: #475569;
  margin-bottom: 20px;
  font-weight: 500;
}

/* 柱状图 */
.bar-chart {
  display: flex;
  justify-content: space-around;
  align-items: flex-end;
  height: 150px;
}

.bar-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 40px;
}

.bar-container {
  width: 30px;
  height: 100px;
  background: #e0e7ff;
  border-radius: 8px;
  display: flex;
  flex-direction: column-reverse;
  margin: 8px 0;
}

.bar-fill {
  width: 100%;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 8px;
  transition: height 0.3s;
}

.bar-label {
  font-size: 0.75rem;
  color: #64748b;
}

.bar-value {
  font-size: 0.85rem;
  font-weight: 600;
  color: #1e293b;
}

/* 环形进度图 */
.progress-circle {
  display: flex;
  justify-content: center;
  margin-bottom: 16px;
}

.circular-chart {
  width: 120px;
  height: 120px;
}

.circle-bg {
  stroke: #e2e8f0;
}

.circle {
  fill: none;
  transition: stroke-dasharray 0.3s;
}

.percentage {
  fill: #1e293b;
  font-size: 0.35rem;
  text-anchor: middle;
  font-weight: 600;
}

.chart-card p {
  font-size: 0.9rem;
  color: #475569;
  margin: 0;
}

/* 响应式 */
@media (max-width: 768px) {
  .home {
    padding: 16px;
  }
  .charts-grid {
    grid-template-columns: 1fr;
  }
  .page-title {
    font-size: 1.5rem;
  }
  .page-title i {
    font-size: 1.5rem;
  }
}
</style>