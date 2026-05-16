<template>
  <div class="card">
    <div class="card-title">📄 报告预览</div>

    <div class="preview-toolbar">
      <div class="toolbar-left">
        <span v-if="selectedSection" class="current-chapter">
          {{ selectedSection.title }}
        </span>
      </div>
      <div class="toolbar-right">
        <el-radio-group v-model="previewMode" size="small">
          <el-radio-button label="preview">预览</el-radio-button>
          <el-radio-button label="markdown">Markdown</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <div v-if="!selectedSection" class="empty-state">
      <el-empty description="请选择章节" :image-size="60" />
    </div>

    <div v-else-if="previewMode === 'preview'" class="preview-content">
      <div class="markdown-body" v-html="renderedContent"></div>
    </div>

    <div v-else class="preview-content markdown-source">
      <pre><code>{{ selectedSection.content }}</code></pre>
    </div>

    <div v-if="selectedSection && selectedSection.sources?.length" class="preview-sources">
      <div class="sources-title">📚 参考来源</div>
      <div class="sources-list">
        <div
          v-for="(source, index) in selectedSection.sources"
          :key="index"
          class="source-item"
        >
          <a :href="source.url" target="_blank">{{ source.title || source.url }}</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { marked } from 'marked'
import { useResearchStore } from '@/stores/research'
import type { SectionResponse } from '@/types'

const store = useResearchStore()

const previewMode = ref('preview')
const selectedSection = ref<SectionResponse | null>(null)

const renderedContent = computed(() => {
  if (!selectedSection.value?.content) return ''
  return marked(selectedSection.value.content)
})

watch(() => store.sections, (sections) => {
  if (sections.length > 0 && !selectedSection.value) {
    selectedSection.value = sections[0]
  }
}, { immediate: true })

function selectSection(section: SectionResponse) {
  selectedSection.value = section
}

defineExpose({ selectSection })
</script>

<style scoped>
.preview-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f0f0f0;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.current-chapter {
  font-size: 14px;
  font-weight: 500;
  color: #1890ff;
}

.preview-content {
  max-height: 500px;
  overflow-y: auto;
  padding: 16px;
  background: #fafafa;
  border-radius: 6px;
}

.markdown-source pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.markdown-source code {
  font-family: 'Monaco', 'Menlo', 'Courier New', monospace;
  font-size: 13px;
  color: #333;
}

.preview-sources {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
}

.sources-title {
  font-size: 13px;
  font-weight: 500;
  color: #333;
  margin-bottom: 8px;
}

.sources-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.source-item {
  font-size: 12px;
}

.source-item a {
  color: #1890ff;
  text-decoration: none;
}

.source-item a:hover {
  text-decoration: underline;
}

.markdown-body {
  font-size: 14px;
  line-height: 1.8;
  color: #333;
}

.markdown-body :deep(h1) {
  font-size: 22px;
  margin: 20px 0 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #1890ff;
}

.markdown-body :deep(h2) {
  font-size: 18px;
  margin: 16px 0 10px;
  padding-bottom: 6px;
  border-bottom: 1px solid #e8e8e8;
}

.markdown-body :deep(h3) {
  font-size: 15px;
  margin: 12px 0 8px;
}

.markdown-body :deep(p) {
  margin: 10px 0;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  margin: 10px 0;
  padding-left: 20px;
}

.markdown-body :deep(li) {
  margin: 4px 0;
}

.markdown-body :deep(blockquote) {
  margin: 12px 0;
  padding: 10px 14px;
  background: #f0f9ff;
  border-left: 4px solid #1890ff;
  color: #666;
}

.markdown-body :deep(code) {
  background: #f5f5f5;
  padding: 2px 5px;
  border-radius: 3px;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
}

.markdown-body :deep(pre) {
  background: #f5f5f5;
  padding: 12px;
  border-radius: 6px;
  overflow-x: auto;
}

.markdown-body :deep(pre code) {
  background: none;
  padding: 0;
}

.markdown-body :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin: 12px 0;
}

.markdown-body :deep(th),
.markdown-body :deep(td) {
  border: 1px solid #e8e8e8;
  padding: 8px 10px;
  text-align: left;
}

.markdown-body :deep(th) {
  background: #fafafa;
  font-weight: 600;
}
</style>
