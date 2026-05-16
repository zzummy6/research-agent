<template>
  <div class="home-page">
    <div class="header">
      <div class="container">
        <h1>🔬 行业研报生成 Agent</h1>
        <p class="subtitle">基于多智能体协作的自动化行业研究报告生成系统</p>
      </div>
    </div>

    <div class="container main-content">
      <div v-if="!store.taskId" class="input-section">
        <el-card class="input-card">
          <template #header>
            <div class="card-header">
              <span>📝 输入研究主题</span>
            </div>
          </template>
          <div class="input-form">
            <el-input
              v-model="topic"
              type="textarea"
              :rows="3"
              placeholder="请输入行业主题，例如：低空经济、人形机器人、AI PC、半导体国产替代..."
              :disabled="store.isLoading"
              @keydown.enter.ctrl="handleStart"
            />
            <div class="input-tip">支持 Ctrl + Enter 快捷键启动</div>
            <el-input
              v-model="requirements"
              type="textarea"
              :rows="2"
              placeholder="补充要求（可选）：如重点关注的方面、特定的报告结构等"
              :disabled="store.isLoading"
              style="margin-top: 12px"
            />
            <el-button
              type="primary"
              size="large"
              :loading="store.isLoading"
              class="start-btn"
              @click="handleStart"
            >
              {{ store.isLoading ? '正在启动...' : '🚀 开始研究' }}
            </el-button>
            <div v-if="store.error" class="error-message">
              {{ store.error }}
            </div>
          </div>
        </el-card>

        <div class="features">
          <div class="feature-card">
            <div class="feature-icon">🤖</div>
            <div class="feature-title">多 Agent 协作</div>
            <div class="feature-desc">规划、搜索、检索、分析、写作、审查六大 Agent 智能协作</div>
          </div>
          <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <div class="feature-title">RAG 增强检索</div>
            <div class="feature-desc">基于 FAISS 向量数据库，精准召回相关证据</div>
          </div>
          <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">实时进度追踪</div>
            <div class="feature-desc">SSE 流式响应，实时展示研究全过程</div>
          </div>
          <div class="feature-card">
            <div class="feature-icon">📄</div>
            <div class="feature-title">多格式导出</div>
            <div class="feature-desc">支持 Markdown / HTML 格式导出报告</div>
          </div>
        </div>
      </div>

      <div v-else class="research-section">
        <div class="research-header">
          <div class="topic-info">
            <h2>研究主题：{{ store.topic }}</h2>
            <div class="status-tags">
              <el-tag :type="statusTagType">{{ store.statusText }}</el-tag>
              <el-tag type="info" v-if="store.phaseText">{{ store.phaseText }}</el-tag>
              <el-tag type="success" v-if="store.progress > 0">{{ store.progress }}%</el-tag>
            </div>
          </div>
          <div class="header-actions">
            <el-button @click="handleReset">新建研究</el-button>
            <el-button type="primary" @click="handleExport('markdown')">导出 MD</el-button>
            <el-button type="primary" @click="handleExport('html')">导出 HTML</el-button>
          </div>
        </div>

        <div class="progress-section">
          <ResearchProgress />
        </div>

        <div class="content-grid">
          <div class="left-column">
            <SourceList />
            <EvidenceDrawer />
          </div>
          <div class="right-column">
            <ChapterTree />
            <ReportPreview />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useResearchStore } from '@/stores/research'
import { ElMessage } from 'element-plus'
import ResearchProgress from '@/components/ResearchProgress.vue'
import SourceList from '@/components/SourceList.vue'
import EvidenceDrawer from '@/components/EvidenceDrawer.vue'
import ChapterTree from '@/components/ChapterTree.vue'
import ReportPreview from '@/components/ReportPreview.vue'

const store = useResearchStore()

const topic = ref('')
const requirements = ref('')

const statusTagType = computed(() => {
  switch (store.status) {
    case 'completed': return 'success'
    case 'failed': return 'danger'
    case 'running': return 'warning'
    default: return 'info'
  }
})

async function handleStart() {
  if (!topic.value.trim()) {
    ElMessage.warning('请输入研究主题')
    return
  }

  await store.startResearch(topic.value.trim(), requirements.value.trim() || undefined)
}

function handleReset() {
  store.reset()
  topic.value = ''
  requirements.value = ''
}

async function handleExport(format: 'markdown' | 'html') {
  try {
    const result = await store.exportReport(format)
    if (result) {
      ElMessage.success(`报告已导出到: ${result.data.file_path}`)
    }
  } catch (e: any) {
    ElMessage.error(e?.message || '导出失败')
  }
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
}

.main-content {
  padding-top: 24px;
}

.input-section {
  max-width: 900px;
  margin: 0 auto;
}

.input-card {
  margin-bottom: 24px;
}

.card-header {
  font-size: 16px;
  font-weight: 600;
}

.input-form {
  padding: 8px 0;
}

.input-tip {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}

.start-btn {
  margin-top: 16px;
  width: 100%;
  height: 48px;
  font-size: 16px;
}

.error-message {
  margin-top: 12px;
  padding: 12px;
  background: #fff2f0;
  border: 1px solid #ffccc7;
  border-radius: 4px;
  color: #ff4d4f;
  font-size: 14px;
}

.features {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-top: 24px;
}

.feature-card {
  background: white;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.feature-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.feature-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.feature-desc {
  font-size: 12px;
  color: #666;
  line-height: 1.5;
}

.research-section {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
