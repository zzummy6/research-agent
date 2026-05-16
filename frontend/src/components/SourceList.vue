<template>
  <div class="card">
    <div class="card-title">🔗 信息来源</div>

    <div v-if="store.sources.length === 0" class="empty-state">
      <el-empty description="暂无来源" :image-size="60" />
    </div>

    <div v-else class="source-list">
      <div
        v-for="source in store.sources"
        :key="source.id"
        class="source-item"
      >
        <div class="source-info">
          <a :href="source.url" target="_blank" class="source-title">
            {{ source.title || '无标题' }}
          </a>
          <div class="source-url">{{ formatUrl(source.url) }}</div>
        </div>
        <el-button
          size="small"
          type="primary"
          link
          @click="showEvidence(source)"
        >
          查看引用
        </el-button>
      </div>
    </div>

    <div v-if="store.sources.length > 0" class="source-stats">
      <span>共 {{ store.sources.length }} 个来源</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useResearchStore } from '@/stores/research'
import type { SourceResponse } from '@/types'
import { ElMessage } from 'element-plus'

const store = useResearchStore()
const emit = defineEmits(['show-evidence'])

function formatUrl(url: string): string {
  try {
    const urlObj = new URL(url)
    return urlObj.hostname + urlObj.pathname.slice(0, 30)
  } catch {
    return url.slice(0, 50)
  }
}

function showEvidence(source: SourceResponse) {
  emit('show-evidence', source)
}

const sources = store.sources
</script>

<style scoped>
.source-list {
  max-height: 300px;
  overflow-y: auto;
}

.source-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  border-bottom: 1px solid #f0f0f0;
  transition: background 0.2s;
}

.source-item:hover {
  background: #fafafa;
}

.source-item:last-child {
  border-bottom: none;
}

.source-info {
  flex: 1;
  min-width: 0;
}

.source-title {
  display: block;
  font-size: 13px;
  color: #1890ff;
  text-decoration: none;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 4px;
}

.source-title:hover {
  text-decoration: underline;
}

.source-url {
  font-size: 11px;
  color: #999;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.source-stats {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
  font-size: 12px;
  color: #666;
  text-align: right;
}
</style>
