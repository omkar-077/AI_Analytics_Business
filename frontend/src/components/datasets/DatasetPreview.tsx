import { useQuery } from '@tanstack/react-query'
import { Skeleton } from '@/components/ui/skeleton'
import { datasetsApi } from '@/lib/datasets'

interface DatasetPreviewProps {
  datasetId: string
}

export default function DatasetPreview({ datasetId }: DatasetPreviewProps) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['dataset-preview', datasetId],
    queryFn: async () => {
      const res = await datasetsApi.preview(datasetId)
      return res.data
    },
    enabled: !!datasetId,
  })

  if (isLoading) {
    return (
      <div className="space-y-2">
        <Skeleton className="h-8 w-full" />
        {[1, 2, 3, 4, 5].map((i) => (
          <Skeleton key={i} className="h-10 w-full" />
        ))}
      </div>
    )
  }

  if (error) {
    return (
      <p className="text-sm text-muted-foreground py-4">
        Preview unavailable for document files. RAG indexing available in Phase 6.
      </p>
    )
  }

  if (!data) return null

  return (
    <div className="overflow-x-auto rounded-xl border border-white/10">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-white/10 bg-white/5">
            {data.columns.map((col) => (
              <th
                key={col}
                className="px-4 py-3 text-left font-medium text-muted-foreground whitespace-nowrap"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.rows.map((row, i) => (
            <tr key={i} className="border-b border-white/5 hover:bg-white/5">
              {data.columns.map((col) => (
                <td key={col} className="px-4 py-2 whitespace-nowrap max-w-[200px] truncate">
                  {row[col] != null ? String(row[col]) : '—'}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <p className="text-xs text-muted-foreground px-4 py-2 border-t border-white/10">
        Showing {data.rows.length} of {data.total_rows.toLocaleString()} rows
      </p>
    </div>
  )
}
