import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { researchApi, streamApi } from '@/api/research'
import type {
  TaskStatus,
  Phase,
  SectionResponse,
  SourceResponse,
  StreamEvent,
  ReviewResult
} from '@/types'

export interface AgentLog {
  agent: string
  action: string
  message: string
  timestamp: string
}

export const useResearchStore = defineStore('research', () => {
  const taskId = ref<number | null>(null)
  const streamId = ref<string | null>(null)
  const topic = ref('')
  const status = ref<TaskStatus>('pending')
  const phase = ref<Phase>('planning')
  const progress = ref(0)

  const sections = ref<SectionResponse[]>([])
  const sources = ref<SourceResponse[]>([])

  const agentLogs = ref<AgentLog[]>([])
  const currentAgent = ref('')
  const currentAction = ref('')

  const outline = ref<{ title: string; description: string; keywords: string[] }[]>([])
  const reviewResult = ref<ReviewResult | null>(null)

  const isLoading = ref(false)
  const isStreaming = ref(false)
  const error = ref<string | null>(null)

  const eventSource = ref<EventSource | null>(null)

  const completedSections = computed(() => sections.value.filter(s => s.status === 'completed'))
  const totalWordCount = computed(() => {
    return sections.value.reduce((sum, s) => sum + (s.content?.length || 0), 0)
  })

  const statusText = computed(() => {
    switch (status.value) {
      case 'pending': return '等待开始'
      case 'running': return '研究进行中'
      case 'completed': return '研究完成'
      case 'failed': return '研究失败'
      default: return '未知状态'
    }
  })

  const phaseText = computed(() => {
    switch (phase.value) {
      case 'planning': return '制定计划'
      case 'searching': return '搜索信息'
      case 'indexing': return '索引内容'
      case 'writing': return '撰写报告'
      case 'reviewing': return '质量审查'
      case 'completed': return '完成'
      default: return ''
    }
  })

  async function startResearch(inputTopic: string, requirements?: string) {
    isLoading.value = true
    error.value = null
    topic.value = inputTopic
    agentLogs.value = []
    sections.value = []
    sources.value = []
    outline.value = []
    reviewResult.value = null

    try {
      const result = await researchApi.startResearch({ topic: inputTopic, requirements })
      taskId.value = result.task_id
      streamId.value = result.stream_id
      status.value = 'running'
      phase.value = 'planning'

      connectStream()
    } catch (e: any) {
      error.value = e.message || '启动研究失败'
      status.value = 'failed'
    } finally {
      isLoading.value = false
    }
  }

  function connectStream() {
    if (!taskId.value) return

    isStreaming.value = true
    const url = streamApi.getStreamUrl(taskId.value)
    eventSource.value = new EventSource(url)

    eventSource.value.onmessage = (event) => {
      try {
        const data: StreamEvent = JSON.parse(event.data)
        handleStreamEvent(data)
      } catch (e) {
        console.error('Failed to parse stream event:', e)
      }
    }

    eventSource.value.onerror = () => {
      isStreaming.value = false
      setTimeout(() => {
        if (status.value === 'running') {
          connectStream()
        }
      }, 3000)
    }
  }

  function handleStreamEvent(event: StreamEvent) {
    switch (event.event) {
      case 'status':
        if (event.data.status === 'completed' || event.data.status === 'failed') {
          status.value = event.data.status
          isStreaming.value = false
          if (eventSource.value) {
            eventSource.value.close()
            eventSource.value = null
          }
        }
        break

      case 'progress':
        phase.value = event.data.phase || 'planning'
        progress.value = event.data.progress || 0
        break

      case 'agent':
        currentAgent.value = event.data.agent || ''
        currentAction.value = event.data.action || ''
        agentLogs.value.push({
          agent: event.data.agent || '',
          action: event.data.action || '',
          message: event.data.message || '',
          timestamp: event.timestamp || new Date().toISOString()
        })
        break

      case 'plan_created':
        outline.value = event.data.outline || []
        break

      case 'search_complete':
        break

      case 'source_indexed':
        sources.value.push({
          id: Date.now(),
          url: event.data.url,
          title: event.data.title,
          created_at: new Date().toISOString()
        })
        break

      case 'chapter_completed':
        const existingIdx = sections.value.findIndex(s => s.id === event.data.section_id)
        if (existingIdx >= 0) {
          sections.value[existingIdx].status = 'completed'
        }
        break

      case 'section_rerun_completed':
        const sectionIdx = sections.value.findIndex(s => s.id === event.data.section_id)
        if (sectionIdx >= 0) {
          sections.value[sectionIdx].status = 'completed'
        }
        break

      case 'review_completed':
        reviewResult.value = {
          is_approved: event.data.is_approved ?? true,
          overall_score: event.data.overall_score ?? 7,
          issues: event.data.issues || [],
          suggestions: event.data.suggestions || [],
          summary: event.data.summary || ''
        }
        break

      case 'error':
        error.value = event.data.error || 'Unknown error'
        break
    }
  }

  async function loadSections() {
    if (!taskId.value) return
    try {
      const result = await researchApi.getSections(taskId.value)
      sections.value = result
    } catch (e: any) {
      console.error('Failed to load sections:', e)
    }
  }

  async function loadSources() {
    if (!taskId.value) return
    try {
      const result = await researchApi.getSources(taskId.value)
      sources.value = result
    } catch (e: any) {
      console.error('Failed to load sources:', e)
    }
  }

  async function rerunSection(sectionId: number) {
    if (!taskId.value) return
    try {
      const result = await researchApi.rerunSection(taskId.value, sectionId)
      const idx = sections.value.findIndex(s => s.id === sectionId)
      if (idx >= 0) {
        sections.value[idx].content = result.content
        sections.value[idx].sources = result.sources
        sections.value[idx].status = 'completed'
      }
    } catch (e: any) {
      console.error('Failed to rerun section:', e)
    }
  }

  async function exportReport(format: 'markdown' | 'html') {
    if (!taskId.value) return
    try {
      const result = await researchApi.exportReport(taskId.value, format)
      return result
    } catch (e: any) {
      console.error('Failed to export:', e)
      throw e
    }
  }

  function reset() {
    if (eventSource.value) {
      eventSource.value.close()
      eventSource.value = null
    }
    taskId.value = null
    streamId.value = null
    topic.value = ''
    status.value = 'pending'
    phase.value = 'planning'
    progress.value = 0
    sections.value = []
    sources.value = []
    agentLogs.value = []
    outline.value = []
    reviewResult.value = null
    isLoading.value = false
    isStreaming.value = false
    error.value = null
  }

  return {
    taskId,
    streamId,
    topic,
    status,
    phase,
    progress,
    sections,
    sources,
    agentLogs,
    currentAgent,
    currentAction,
    outline,
    reviewResult,
    isLoading,
    isStreaming,
    error,
    completedSections,
    totalWordCount,
    statusText,
    phaseText,
    startResearch,
    loadSections,
    loadSources,
    rerunSection,
    exportReport,
    reset
  }
})
