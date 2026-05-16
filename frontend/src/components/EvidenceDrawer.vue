<template>
  <el-drawer
    v-model="drawerVisible"
    title="📖 证据来源"
    direction="rtl"
    size="400px"
  >
    <div v-if="!currentSource" class="empty-state">
      <el-empty description="请选择来源" :image-size="60" />
    </div>

    <div v-else class="evidence-content">
      <div class="source-header">
        <a :href="currentSource.url" target="_blank" class="source-title">
          {{ currentSource.title || '无标题' }}
        </a>
        <div class="source-url">{{ currentSource.url }}</div>
      </div>

      <div class="evidence-section">
        <div class="section-title">摘要片段</div>
        <div class="snippet-list">
          <div
            v-for="(snippet, index) in snippets"
            :key="index"
            class="snippet-item"
            :class="{ active: selectedSnippet === index }"
            @click="selectedSnippet = index"
          >
            {{ snippet }}
          </div>
        </div>
      </div>

      <div class="evidence-section">
        <div class="section-title">全文预览</div>
        <div class="full-content">
          {{ currentContent || '暂无全文内容' }}
        </div>
      </div>

      <div class="evidence-actions">
        <el-button type="primary" @click="copyContent">
          复制内容
        </el-button>
        <el-button @click="openInBrowser">
          在浏览器中打开
        </el-button>
      </div>
    </div>

    <div v-if="store.sections.length > 0" class="section-evidence">
      <div class="section-title">各章节引用来源</div>
      <div class="section-list">
        <div
          v-for="section in store.sections"
          :key="section.id"
          class="section-item"
        >
          <div class="section-header" @click="toggleSection(section.id)">
            <span class="section-title-text">{{ section.title }}</span>
            <el-icon>
              <ArrowRight v-if="!expandedSections[section.id]" />
              <ArrowDown v-else />
            </el-icon>
          </div>
          <div v-if="expandedSections[section.id]" class="section-sources">
            <div
              v-for="(source, sIdx) in section.sources"
              :key="sIdx"
              class="source-item"
              @click="showSourceDetail(source)"
            >
              <span class="source-title">{{ source.title || '来源' + (sIdx + 1) }}</span>
            </div>
            <div v-if="!section.sources?.length" class="no-sources">
              暂无引用
            </div>
          </div>
        </div>
      </div>
    </div>
  </el-drawer>
</template>

<script setup lang="ts">
import { ref, watch, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { ArrowRight, ArrowDown } from '@element-plus/icons-vue'
import { useResearchStore } from '@/stores/research'
import type { SourceResponse, Source } from '@/types'

const store = useResearchStore()

const drawerVisible = ref(false)
const currentSource = ref<SourceResponse | Source | null>(null)
const selectedSnippet = ref(0)
const expandedSections = reactive<Record<number, boolean>>({})

const snippets = ref<string[]>([])

const currentContent = computed(() => {
  if ('content' in currentSource.value!) {
    return currentSource.value!.content
  }
  if ('snippet' in currentSource.value!) {
    return currentSource.value!.snippet
  }
  return ''
})

watch(() => currentSource.value, (source) => {
  if (source) {
    const content = 'content' in source ? source.content : 'snippet' in source ? source.snippet : ''
    const sentences = String(content || '').split(/[。！？\n]/).filter(s => s.trim().length > 20)
    snippets.value = sentences.slice(0, 5)
  }
})

function showEvidence(source?: SourceResponse | Source) {
  if (source) {
    currentSource.value = source
  }
  drawerVisible.value = true
}

function showSourceDetail(source: Source) {
  currentSource.value = source
  snippets.value = source.snippet ? [source.snippet] : []
}

function toggleSection(sectionId: number) {
  expandedSections[sectionId] = !expandedSections[sectionId]
}

function copyContent() {
  const content = currentContent.value
  if (content) {
    navigator.clipboard.writeText(content as string)
    ElMessage.success('已复制到剪贴板')
  }
}

function openInBrowser() {
  if (currentSource.value?.url) {
    window.open(currentSource.value.url, '_blank')
  }
}

defineExpose({ showEvidence })
</script>

<style scoped>
.evidence-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.source-header {
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.source-title {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #1890ff;
  text-decoration: none;
  margin-bottom: 6px;
}

.source-title:hover {
  text-decoration: underline;
}

.source-url {
  font-size: 11px;
  color: #999;
  word-break: break-all;
}

.evidence-section {
  padding: 12px;
  background: #fafafa;
  border-radius: 6px;
}

.section-title {
  font-size: 13px;
  font-weight: 500;
  color: #333;
  margin-bottom: 10px;
}

.snippet-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.snippet-item {
  font-size: 13px;
  color: #666;
  padding: 8px;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  border: 1px solid transparent;
  transition: all 0.2s;
}

.snippet-item:hover {
  border-color: #1890ff;
}

.snippet-item.active {
  border-color: #1890ff;
  background: #e6f7ff;
}

.full-content {
  font-size: 13px;
  color: #666;
  line-height: 1.6;
  max-height: 200px;
  overflow-y: auto;
  white-space: pre-wrap;
}

.evidence-actions {
  display: flex;
  gap: 8px;
}

.section-evidence {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}

.section-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.section-item {
  border: 1px solid #e8e8e8;
  border-radius: 6px;
  overflow: hidden;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: #fafafa;
  cursor: pointer;
  transition: background 0.2s;
}

.section-header:hover {
  background: #f0f0f0;
}

.section-title-text {
  font-size: 13px;
  font-weight: 500;
  color: #333;
}

.section-sources {
  padding: 8px;
  background: white;
}

.source-item {
  padding: 8px;
  cursor: pointer;
  border-radius: 4px;
  transition: background 0.2s;
}

.source-item:hover {
  background: #f0f9ff;
}

.source-item .source-title {
  font-size: 12px;
  color: #1890ff;
}

.no-sources {
  font-size: 12px;
  color: #999;
  text-align: center;
  padding: 8px;
}
</style>
