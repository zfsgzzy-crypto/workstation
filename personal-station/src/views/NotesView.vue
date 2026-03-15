<template>
  <div class="notes-wrapper">
    <router-view />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { request } from '@/utils/request'  // 根据路径调整

const router = useRouter()
const route = useRoute()

const notes = ref([])
const searchQuery = ref('')
const loading = ref(false)
const showDeleteConfirm = ref(false)
const noteToDelete = ref(null)

// 过滤后的笔记
const filteredNotes = computed(() => {
  if (!searchQuery.value) return notes.value
  const q = searchQuery.value.toLowerCase()
  return notes.value.filter(note => 
    note.title.toLowerCase().includes(q) || 
    note.content.toLowerCase().includes(q)
  )
})

// 获取笔记列表
const fetchNotes = async () => {
  loading.value = true
  try {
    notes.value = await request('/notes/')
  } catch (error) {
    console.error('获取笔记失败', error)
    // 可添加错误提示
  } finally {
    loading.value = false
  }
}

// 监听路由变化（当从编辑器返回时重新获取）
watch(() => route.path, (newPath) => {
  if (newPath === '/dashboard/notes') {
    fetchNotes()
  }
}, { immediate: true })

onMounted(fetchNotes)

// 创建新笔记
const createNewNote = () => {
  router.push('/dashboard/notes/new')
}

// 编辑笔记
const editNote = (note) => {
  router.push(`/dashboard/notes/${note.id}`)
}

// 删除笔记
const confirmDelete = (note) => {
  noteToDelete.value = note
  showDeleteConfirm.value = true
}

const cancelDelete = () => {
  showDeleteConfirm.value = false
  noteToDelete.value = null
}

const deleteNote = async () => {
  if (!noteToDelete.value) return
  try {
    await request(`/notes/${noteToDelete.value.id}/`, { method: 'DELETE' })
    // 从列表中移除
    notes.value = notes.value.filter(n => n.id !== noteToDelete.value.id)
  } catch (error) {
    console.error('删除失败', error)
  } finally {
    cancelDelete()
  }
}

// 辅助函数
const formatDate = (dateStr) => { /* ... */ }
const renderMarkdown = (content) => { /* ... */ }
const getNotePreview = (content) => { /* ... */ }
</script>

<style scoped>
.notes-wrapper {
  height: 100%;
}
</style>