<template>
  <div class="card">
    <div class="card-title">📑 报告章节</div>

    <div v-if="store.sections.length === 0" class="empty-state">
      <el-empty description="暂无章节" :image-size="60" />
    </div>

    <div v-else class="chapter-list">
      <div
        v-for="(section, index) in store.sections"
        :key="section.id"
        class="chapter-item"
        :class="{ active: activeSection === section.id }"
        @click="selectSection(section)"
      >
        <div class="chapter-header">
          <span class="chapter-index">{{ index + 1 }}</span>
          <span class="chapter-title">{{ section.title }}</span>
          <el-tag
            :type="section.status === 'completed' ? 'success' : 'warning'"
            size="small"
          >
            {{ section.status === 'completed' ? '已完成' : '生成中' }}
          </el-tag>
        </div>
        <div class="chapter-meta">
          <span class="word-count">{{ section.content?.length ? Math.round(section.content.length / 2) : 0 }} 字</span>
          <span v-if="section.sources?.length" class="source-count">
            📚 {{ section.sources.length }} 来源
          </span>
        </div>
        <div v-if="section.status === 'completed'" class="chapter-actions">
          <el-button
            size="small"
            type="primary"
            link
            @click.stop="handleRerun(section)"
          >
            🔄 重新生成
          </el-button>
          <el-button
            size="small"
            type="primary"
            link
            @click.stop="showSources(section)"
          >
            📖 查看来源
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useResearchStore } from '@/stores/research'
import type { SectionResponse } from '@/types'
import { ElMessage } from 'element-plus'

const store = useResearchStore()
const emit = defineEmits(['select-section', 'show-sources'])

const activeSection = ref<number | null>(null)

watch(() => store.sections, (newSections) => {
  if (newSections.length > 0 && activeSection.value === null) {
    activeSection.value = newSections[0].id
    emit('select-section', newSections[0])
  }
}, { immediate: true })

function selectSection(section: SectionResponse) {
  activeSection.value = section.id
  emit('select-section', section)
}

async function handleRerun(section: SectionResponse) {
  try {
    await store.rerunSection(section.id)
    ElMessage.success(`"${section.title}" 重新生成完成`)
  } catch (e: any) {
    ElMessage.error(e.message || '重新生成失败')
  }
}

function showSources(section: SectionResponse) {
  emit('show-sources', section)
}
</script>

<style scoped>
.chapter-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.chapter-item {
  padding: 12px;
  border: 1px solid #e8e8e8;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.chapter-item:hover {
  border-color: #1890ff;
  background: #f0f9ff;
}

.chapter-item.active {
  border-color: #1890ff;
  background: #e6f7ff;
}

.chapter-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.chapter-index {
  width: 20px;
  height: 20px;
  background: #1890ff;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  flex-shrink: 0;
}

.chapter-title {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  color: #1a1a1a;
}

.chapter-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

.chapter-actions {
  display: flex;
  gap: 8px;
}
</style>
