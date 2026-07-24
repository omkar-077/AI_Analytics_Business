import { useCallback, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Upload, FileSpreadsheet, X, Loader2, CheckCircle2, AlertCircle } from 'lucide-react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { datasetsApi } from '@/lib/datasets'

interface DatasetUploadProps {
  onUploadComplete?: () => void
}

interface UploadItem {
  file: File
  status: 'pending' | 'uploading' | 'success' | 'error'
  error?: string
}

const ACCEPTED = '.csv,.xlsx,.xls,.json,.txt,.pdf,.docx'

export default function DatasetUpload({ onUploadComplete }: DatasetUploadProps) {
  const [isDragging, setIsDragging] = useState(false)
  const [queue, setQueue] = useState<UploadItem[]>([])
  const queryClient = useQueryClient()

  const uploadMutation = useMutation({
    mutationFn: async (files: File[]) => {
      if (files.length === 1) {
        await datasetsApi.upload(files[0])
      } else {
        await datasetsApi.uploadMultiple(files)
      }
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['datasets'] })
      onUploadComplete?.()
    },
  })

  const processFiles = useCallback(
    async (files: FileList | File[]) => {
      const fileArray = Array.from(files)
      if (fileArray.length === 0) return

      setQueue(fileArray.map((file) => ({ file, status: 'uploading' as const })))

      try {
        await uploadMutation.mutateAsync(fileArray)
        setQueue(fileArray.map((file) => ({ file, status: 'success' as const })))
        setTimeout(() => setQueue([]), 3000)
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : 'Upload failed'
        setQueue(fileArray.map((file) => ({ file, status: 'error' as const, error: message })))
      }
    },
    [uploadMutation]
  )

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragging(false)
      processFiles(e.dataTransfer.files)
    },
    [processFiles]
  )

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) processFiles(e.target.files)
    e.target.value = ''
  }

  return (
    <div className="space-y-4">
      <div
        onDragOver={(e) => {
          e.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={`relative border-2 border-dashed rounded-xl p-12 text-center transition-all cursor-pointer group ${
          isDragging
            ? 'border-violet-500 bg-violet-500/10 scale-[1.01]'
            : 'border-white/20 hover:border-violet-500/50'
        }`}
      >
        <input
          type="file"
          multiple
          accept={ACCEPTED}
          onChange={handleFileInput}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
        />
        <Upload
          className={`h-12 w-12 mx-auto mb-4 transition-colors ${
            isDragging ? 'text-violet-400' : 'text-muted-foreground group-hover:text-violet-400'
          }`}
        />
        <p className="text-lg font-medium mb-2">Drop files here or click to browse</p>
        <p className="text-sm text-muted-foreground mb-4">
          CSV, XLSX, JSON, PDF, DOCX, TXT — up to 100MB per file
        </p>
        <Button variant="outline" type="button" className="pointer-events-none">
          Browse Files
        </Button>
      </div>

      <AnimatePresence>
        {queue.length > 0 && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="space-y-2"
          >
            {queue.map((item, i) => (
              <div
                key={`${item.file.name}-${i}`}
                className="flex items-center gap-3 p-3 rounded-lg bg-white/5 border border-white/10"
              >
                <FileSpreadsheet className="h-5 w-5 text-violet-400 shrink-0" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">{item.file.name}</p>
                  {item.error && <p className="text-xs text-red-400">{item.error}</p>}
                </div>
                {item.status === 'uploading' && (
                  <Loader2 className="h-5 w-5 animate-spin text-violet-400" />
                )}
                {item.status === 'success' && (
                  <CheckCircle2 className="h-5 w-5 text-emerald-400" />
                )}
                {item.status === 'error' && <AlertCircle className="h-5 w-5 text-red-400" />}
                {item.status !== 'uploading' && (
                  <button onClick={() => setQueue((q) => q.filter((_, idx) => idx !== i))}>
                    <X className="h-4 w-4 text-muted-foreground hover:text-foreground" />
                  </button>
                )}
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
