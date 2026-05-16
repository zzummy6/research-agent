<template>
  <div class="card">
    <div class="card-title">📊 研究进度</div>

    <div class="progress-bar">
      <el-progress
        :percentage="store.progress"
        :status="progressStatus"
        :stroke-width="12"
        striped
        striped-flow
      />
    </div>

    <div class="timeline">
      <div
        v-for="(phaseItem, index) in phases"
        :key="phaseItem.key"
        class="timeline-item"
        :class="{ active: isPhaseActive(phaseItem.key), completed: isPhaseCompleted(phaseItem.key) }"
      >
        <div class="timeline-marker">
          <el-icon v-if="isPhaseCompleted(phaseItem.key)" color="#52c41a"><Check /></el-icon>
          <span v-else>{{ index + 1 }}</span>
        </div>
        <div class="timeline-content">
          <div class="timeline-title">{{ phaseItem.label }}</div>
          <div class="timeline-desc">{{ phaseItem.desc }}</div>
        </div>
      </div>
    </div>

    <div v-if="store.agentLogs.length > 0" class="agent-logs">
      <div class="logs-title">🔄 当前活动</div>
      <div class="logs-list">
        <div
          v-for="(log, index) in recentLogs"
          :key="index"
          class="log-item"
        >
          <span class="log-agent">{{ log.agent }}</span>
          <span class="log-message">{{ log.message }}</span>
        </div>
      </div>
    </div>

    <div v-if="store.reviewResult" class="review-result">
      <div class="review-title">✅ 质量审查结果</div>
      <div class="review-score">
        <el-rate v-model="store.reviewResult.overall_score" disabled show-score disabled-void-color="#1890ff" />
      </div>
      <div class="review-summary">{{ store.reviewResult.summary || store.reviewResult.final_summary }}</div>
      <div v-if="store.reviewResult.suggestions.length > 0" class="review-suggestions">
        <div class="suggestion-label">建议：</div>
        <ul>
          <li v-for="(suggestion, index) in store.reviewResult.suggestions" :key="index">
            {{ suggestion }}
          </li>
        </ul>
      </div>
    </div>

    <div v-if="store.status === 'completed'" class="completion-info">
      <el-icon color="#52c41a"><CircleCheck /></el-icon>
      <span>报告生成完成！共 {{ store.sections.length }} 章，{{ wordCount }} 字</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Check, CircleCheck } from '@element-plus/icons-vue'
import { useResearchStore } from '@/stores/research'
import type { Phase } from '@/types'

const store = useResearchStore()

const phases = [
  { key: 'planning', label: '制定计划', desc: '分析主题，制定章节大纲' },
  { key: 'searching', label: '搜索信息', desc: '批量搜索相关资料' },
  { key: 'indexing', label: '索引内容', desc: '抓取网页，构建向量索引' },
  { key: 'writing', label: '撰写报告', desc: '基于证据生成报告内容' },
  { key: 'reviewing', label: '质量审查', desc: '审查内容质量' }
]

const progressStatus = computed(() => {
  if (store.status === 'completed') return 'success'
  if (store.status === 'failed') return 'exception'
  return ''
})

const phaseOrder: Phase[] = ['planning', 'searching', 'indexing', 'writing', 'reviewing', 'completed']

function isPhaseActive(phaseKey: string): boolean {
  return store.phase === phaseKey
}

function isPhaseCompleted(phaseKey: string): boolean {
  const currentIndex = phaseOrder.indexOf(store.phase)
  const phaseIndex = phaseOrder.indexOf(phaseKey as Phase)
  return phaseIndex < currentIndex
}

const recentLogs = computed(() => {
  return store.agentLogs.slice(-5).reverse()
})

const wordCount = computed(() => {
  return Math.round(store.totalWordCount / 2)
})
</script>

<style scoped>
.progress-bar {
  margin-bottom: 24px;
}

.timeline {
  display: flex;
  justify-content: space-between;
  margin-bottom: 24px;
  position: relative;
}

.timeline::before {
  content: '';
  position: absolute;
  top: 12px;
  left: 24px;
  right: 24px;
  height: 2px;
  background: #e8e8e8;
}

.timeline-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 1;
  flex: 1;
}

.timeline-marker {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #f0f0f0;
  border: 2px solid #d9d9d9;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
  transition: all 0.3s;
}

.timeline-item.active .timeline-marker {
  background: #1890ff;
  border-color: #1890ff;
  color: white;
  box-shadow: 0 0 0 4px rgba(24, 144, 255, 0.2);
}

.timeline-item.completed .timeline-marker {
  background: #52c41a;
  border-color: #52c41a;
  color: white;
}

.timeline-content {
  text-align: center;
}

.timeline-title {
  font-size: 13px;
  font-weight: 500;
  color: #333;
  margin-bottom: 2px;
}

.timeline-item.active .timeline-title {
  color: #1890ff;
}

.timeline-item.completed .timeline-title {
  color: #52c41a;
}

.timeline-desc {
  font-size: 11px;
  color: #999;
}

.agent-logs {
  background: #fafafa;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 16px;
}

.logs-title {
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

.logs-list {
  max-height: 100px;
  overflow-y: auto;
}

.log-item {
  font-size: 12px;
  padding: 4px 0;
  border-bottom: 1px solid #f0f0f0;
}

.log-item:last-child {
  border-bottom: none;
}

.log-agent {
  color: #1890ff;
  font-weight: 500;
  margin-right: 8px;
}

.log-message {
  color: #666;
}

.review-result {
  background: #f6ffed;
  border: 1px solid #b7eb8f;
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 16px;
}

.review-title {
  font-size: 13px;
  font-weight: 500;
  color: #52c41a;
  margin-bottom: 8px;
}

.review-score {
  margin-bottom: 8px;
}

.review-summary {
  font-size: 13px;
  color: #333;
  margin-bottom: 8px;
}

.review-suggestions {
  font-size: 12px;
  color: #666;
}

.suggestion-label {
  font-weight: 500;
  margin-bottom: 4px;
}

.review-suggestions ul {
  margin: 0;
  padding-left: 16px;
}

.review-suggestions li {
  margin: 2px 0;
}

.completion-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px;
  background: #f6ffed;
  border: 1px solid #b7eb8f;
  border-radius: 6px;
  color: #52c41a;
  font-size: 14px;
}
</style>
