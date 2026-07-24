import { motion } from 'framer-motion'
import {
  Key,
  Link2,
  Target,
  BarChart3,
  Calendar,
  Hash,
  Type,
  Tag,
} from 'lucide-react'
import type { DatasetUnderstanding } from '@/types/dataset'
import { domainLabel } from '@/lib/datasets'

interface DatasetMetadataPanelProps {
  understanding: DatasetUnderstanding
}

const semanticIcons: Record<string, typeof Hash> = {
  numerical: Hash,
  categorical: Tag,
  target: Target,
  date: Calendar,
  text: Type,
  primary_key: Key,
  foreign_key: Link2,
}

const semanticColors: Record<string, string> = {
  numerical: 'text-blue-400 bg-blue-500/20',
  categorical: 'text-violet-400 bg-violet-500/20',
  target: 'text-emerald-400 bg-emerald-500/20',
  date: 'text-amber-400 bg-amber-500/20',
  text: 'text-pink-400 bg-pink-500/20',
  primary_key: 'text-cyan-400 bg-cyan-500/20',
  foreign_key: 'text-orange-400 bg-orange-500/20',
  boolean: 'text-gray-400 bg-gray-500/20',
  identifier: 'text-indigo-400 bg-indigo-500/20',
}

export default function DatasetMetadataPanel({ understanding }: DatasetMetadataPanelProps) {
  return (
    <div className="space-y-6">
      {/* Summary */}
      <div className="p-4 rounded-xl bg-gradient-to-r from-violet-500/10 to-blue-500/10 border border-violet-500/20">
        <div className="flex items-center gap-2 mb-2">
          <BarChart3 className="h-5 w-5 text-violet-400" />
          <span className="font-semibold">
            {domainLabel(understanding.dataset_domain)} Dataset
          </span>
          <span className="text-xs text-muted-foreground">
            ({(understanding.domain_confidence * 100).toFixed(0)}% confidence)
          </span>
        </div>
        <p className="text-sm text-muted-foreground">{understanding.summary}</p>
      </div>

      {/* Key findings */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {understanding.suggested_target_column && (
          <div className="p-3 rounded-lg bg-white/5 border border-white/10">
            <p className="text-xs text-muted-foreground">Suggested Target</p>
            <p className="text-sm font-medium truncate">{understanding.suggested_target_column}</p>
          </div>
        )}
        <div className="p-3 rounded-lg bg-white/5 border border-white/10">
          <p className="text-xs text-muted-foreground">Columns</p>
          <p className="text-sm font-medium">{understanding.columns.length}</p>
        </div>
        <div className="p-3 rounded-lg bg-white/5 border border-white/10">
          <p className="text-xs text-muted-foreground">Primary Keys</p>
          <p className="text-sm font-medium">{understanding.primary_key_candidates.length}</p>
        </div>
        <div className="p-3 rounded-lg bg-white/5 border border-white/10">
          <p className="text-xs text-muted-foreground">Relationships</p>
          <p className="text-sm font-medium">{understanding.relationships.length}</p>
        </div>
      </div>

      {/* Column profiles */}
      <div>
        <h3 className="text-sm font-semibold mb-3">Column Analysis</h3>
        <div className="space-y-2 max-h-96 overflow-y-auto pr-2">
          {understanding.columns.map((col, i) => {
            const Icon = semanticIcons[col.semantic_type] || Hash
            const colorClass = semanticColors[col.semantic_type] || 'text-gray-400 bg-gray-500/20'

            return (
              <motion.div
                key={col.name}
                initial={{ opacity: 0, y: 5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
                className="p-3 rounded-lg bg-white/5 border border-white/10"
              >
                <div className="flex items-center justify-between gap-2 mb-1">
                  <div className="flex items-center gap-2 min-w-0">
                    <div className={`p-1.5 rounded-md ${colorClass}`}>
                      <Icon className="h-3.5 w-3.5" />
                    </div>
                    <span className="font-medium text-sm truncate">{col.name}</span>
                  </div>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${colorClass}`}>
                    {col.semantic_type.replace('_', ' ')}
                  </span>
                </div>
                <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground ml-9">
                  <span>{col.dtype}</span>
                  <span>{col.unique_count} unique</span>
                  {col.null_percentage > 0 && <span>{col.null_percentage}% null</span>}
                  {col.mean_value != null && <span>μ={col.mean_value}</span>}
                  {col.referenced_column && (
                    <span>→ {col.referenced_column}</span>
                  )}
                </div>
              </motion.div>
            )
          })}
        </div>
      </div>

      {/* Relationships */}
      {understanding.relationships.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold mb-3">Detected Relationships</h3>
          <div className="space-y-2">
            {understanding.relationships.map((rel, i) => (
              <div
                key={i}
                className="flex items-center gap-2 p-3 rounded-lg bg-white/5 border border-white/10 text-sm"
              >
                <Link2 className="h-4 w-4 text-orange-400 shrink-0" />
                <span>{rel.source_column}</span>
                <span className="text-muted-foreground">→</span>
                <span>{rel.target_column}</span>
                <span className="text-xs text-muted-foreground ml-auto">
                  {(rel.confidence * 100).toFixed(0)}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
