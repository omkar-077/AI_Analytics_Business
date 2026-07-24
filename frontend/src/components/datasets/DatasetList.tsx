import { motion } from 'framer-motion'
import {
  Database,
  Trash2,
  Eye,
  RefreshCw,
  FileSpreadsheet,
} from 'lucide-react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { datasetsApi, domainLabel, formatFileSize, statusColor } from '@/lib/datasets'
import type { Dataset } from '@/types/dataset'

interface DatasetListProps {
  datasets: Dataset[]
  isLoading: boolean
  selectedId?: string | null
  onSelect: (dataset: Dataset) => void
}

export default function DatasetList({
  datasets,
  isLoading,
  selectedId,
  onSelect,
}: DatasetListProps) {
  const queryClient = useQueryClient()

  const deleteMutation = useMutation({
    mutationFn: (id: string) => datasetsApi.delete(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['datasets'] }),
  })

  const reanalyzeMutation = useMutation({
    mutationFn: (id: string) => datasetsApi.reanalyze(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] })
      queryClient.invalidateQueries({ queryKey: ['dataset'] })
    },
  })

  if (isLoading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3].map((i) => (
          <Skeleton key={i} className="h-20 w-full rounded-xl" />
        ))}
      </div>
    )
  }

  if (datasets.length === 0) {
    return (
      <div className="text-center py-12 text-muted-foreground">
        <Database className="h-12 w-12 mx-auto mb-4 opacity-50" />
        <p>No datasets uploaded yet</p>
        <p className="text-sm mt-1">Upload a file to begin autonomous analysis</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {datasets.map((dataset, i) => (
        <motion.div
          key={dataset.id}
          initial={{ opacity: 0, x: -10 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.05 }}
          className={`p-4 rounded-xl border transition-all cursor-pointer ${
            selectedId === dataset.id
              ? 'bg-violet-500/10 border-violet-500/40'
              : 'bg-white/5 border-white/10 hover:border-violet-500/20'
          }`}
          onClick={() => onSelect(dataset)}
        >
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-start gap-3 min-w-0">
              <div className="p-2 rounded-lg bg-violet-500/20 shrink-0">
                <FileSpreadsheet className="h-5 w-5 text-violet-400" />
              </div>
              <div className="min-w-0">
                <p className="font-medium truncate">{dataset.name}</p>
                <p className="text-xs text-muted-foreground truncate">
                  {dataset.original_filename} · v{dataset.version}
                </p>
                <div className="flex flex-wrap gap-2 mt-2">
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full border ${statusColor(dataset.status)}`}
                  >
                    {dataset.status}
                  </span>
                  {dataset.dataset_domain && (
                    <span className="text-xs px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/30">
                      {domainLabel(dataset.dataset_domain)}
                    </span>
                  )}
                  <span className="text-xs text-muted-foreground">
                    {formatFileSize(dataset.file_size_bytes)}
                  </span>
                  {dataset.row_count != null && (
                    <span className="text-xs text-muted-foreground">
                      {dataset.row_count.toLocaleString()} rows
                    </span>
                  )}
                </div>
              </div>
            </div>

            <div className="flex gap-1 shrink-0" onClick={(e) => e.stopPropagation()}>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8"
                onClick={() => onSelect(dataset)}
              >
                <Eye className="h-4 w-4" />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8"
                disabled={reanalyzeMutation.isPending}
                onClick={() => reanalyzeMutation.mutate(dataset.id)}
              >
                <RefreshCw
                  className={`h-4 w-4 ${reanalyzeMutation.isPending ? 'animate-spin' : ''}`}
                />
              </Button>
              <Button
                variant="ghost"
                size="icon"
                className="h-8 w-8 text-red-400 hover:text-red-300"
                disabled={deleteMutation.isPending}
                onClick={() => deleteMutation.mutate(dataset.id)}
              >
                <Trash2 className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </motion.div>
      ))}
    </div>
  )
}
