export interface SearchResult {
  url: string
  title: string
  snippet: string
}

export interface CleanPage {
  url: string
  title: string
  content: string
  author?: string
  publish_date?: string
}

export interface DocumentChunk {
  text: string
  metadata: Record<string, any>
}

export interface VectorIndexResult {
  index_id: string
  chunk_count: number
}

export interface Evidence {
  content: string
  source_url: string
  source_title: string
  score: number
}

export interface ExportResult {
  file_path: string
  format: string
}

export interface ResearchStartRequest {
  topic: string
  requirements?: string
}

export interface TaskStatusResponse {
  id: number
  topic: string
  status: string
  created_at: string
  updated_at: string
}

export interface SectionResponse {
  id: number
  title: string
  content: string
  order_index: number
  status: string
  sources: Source[]
}

export interface Source {
  url: string
  title: string
  snippet?: string
}

export interface SourceResponse {
  id: number
  url: string
  title?: string
  created_at: string
}

export interface StreamEvent {
  event: string
  data: Record<string, any>
  timestamp?: string
}

export interface ChapterOutline {
  title: string
  description: string
  keywords: string[]
}

export interface PlanResponse {
  outline: ChapterOutline[]
  search_queries: string[]
}

export interface FullReportResponse {
  task_id: number
  topic: string
  status: string
  sections: SectionResponse[]
}

export interface ReviewResult {
  is_approved: boolean
  overall_score: number
  issues: string[]
  suggestions: string[]
  summary: string
  final_summary?: string
}

export type TaskStatus = 'pending' | 'running' | 'completed' | 'failed'

export type Phase = 'planning' | 'searching' | 'indexing' | 'writing' | 'reviewing' | 'completed'
