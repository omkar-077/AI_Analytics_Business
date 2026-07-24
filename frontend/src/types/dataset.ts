export type DatasetStatus = 'uploaded' | 'processing' | 'analyzed' | 'failed'
export type DatasetDomain =
  | 'sales'
  | 'finance'
  | 'healthcare'
  | 'hr'
  | 'retail'
  | 'education'
  | 'manufacturing'
  | 'general'

export type FileType = 'csv' | 'excel' | 'json' | 'txt' | 'pdf' | 'docx'

export type ColumnSemanticType =
  | 'categorical'
  | 'numerical'
  | 'target'
  | 'date'
  | 'text'
  | 'primary_key'
  | 'foreign_key'
  | 'boolean'
  | 'identifier'

export interface ColumnProfile {
  name: string
  dtype: string
  semantic_type: ColumnSemanticType
  null_count: number
  null_percentage: number
  unique_count: number
  sample_values: string[]
  min_value?: number | null
  max_value?: number | null
  mean_value?: number | null
  referenced_column?: string | null
  is_potential_key: boolean
}

export interface RelationshipHint {
  source_column: string
  target_column: string
  relationship_type: string
  confidence: number
}

export interface DatasetUnderstanding {
  dataset_domain: DatasetDomain
  domain_confidence: number
  columns: ColumnProfile[]
  relationships: RelationshipHint[]
  suggested_target_column?: string | null
  primary_key_candidates: string[]
  foreign_key_candidates: string[]
  summary: string
}

export interface Dataset {
  id: string
  name: string
  original_filename: string
  file_type: FileType
  file_size_bytes: number
  version: number
  status: DatasetStatus
  encoding?: string | null
  row_count?: number | null
  column_count?: number | null
  dataset_domain?: DatasetDomain | null
  parent_id?: string | null
  processing_error?: string | null
  created_at: string
  updated_at: string
}

export interface DatasetDetail extends Dataset {
  understanding?: DatasetUnderstanding | null
}

export interface DatasetPreview {
  columns: string[]
  rows: Record<string, string | number | boolean | null>[]
  total_rows: number
  preview_limit: number
}

export interface DatasetListResponse {
  items: Dataset[]
  total: number
  page: number
  page_size: number
}

export interface UploadResponse {
  dataset: Dataset
  message: string
}

export interface MultiUploadResponse {
  uploaded: Dataset[]
  failed: { filename: string; error: string }[]
  total_uploaded: number
  total_failed: number
}
