import request from './request'
import type {
  ResearchStartRequest,
  TaskStatusResponse,
  SectionResponse,
  SourceResponse,
  FullReportResponse,
  ExportResult
} from '@/types'

const baseURL = (import.meta.env.VITE_API_BASE_URL as string) || 'http://localhost:8000'

export const researchApi = {
  startResearch: (data: ResearchStartRequest) => {
    return request.post<{
      task_id: number
      stream_id: string
      topic: string
      status: string
    }>('/api/research/start', data)
  },

  getTaskStatus: (taskId: number) => {
    return request.get<TaskStatusResponse>(`/api/research/${taskId}`)
  },

  getSections: (taskId: number) => {
    return request.get<SectionResponse[]>(`/api/research/${taskId}/sections`)
  },

  getSources: (taskId: number) => {
    return request.get<SourceResponse[]>(`/api/research/${taskId}/sources`)
  },

  rerunSection: (taskId: number, sectionId: number) => {
    return request.post<{
      section_id: number
      title: string
      content: string
      sources: any[]
    }>(`/api/research/${taskId}/rerun-section?section_id=${sectionId}`)
  },

  exportReport: (taskId: number, format: 'markdown' | 'html' = 'markdown') => {
    return request.get<ExportResult>(`/api/research/${taskId}/export?format=${format}`)
  },

  getFullReport: (taskId: number) => {
    return request.get<FullReportResponse>(`/api/research/${taskId}/full-report`)
  }
}

export const streamApi = {
  getStreamUrl: (taskId: number) => {
    return `${baseURL}/api/research/${taskId}/stream`
  }
}
