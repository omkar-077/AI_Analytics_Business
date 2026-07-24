import { useState } from 'react'
import { motion } from 'framer-motion'
import { useQuery } from '@tanstack/react-query'
import { Database, Upload, Table2, Brain } from 'lucide-react'
import AppLayout from '@/components/layout/AppLayout'
import DatasetUpload from '@/components/datasets/DatasetUpload'
import DatasetList from '@/components/datasets/DatasetList'
import DatasetPreview from '@/components/datasets/DatasetPreview'
import DatasetMetadataPanel from '@/components/datasets/DatasetMetadataPanel'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { datasetsApi } from '@/lib/datasets'
import type { Dataset } from '@/types/dataset'

export default function DatasetsPage() {
  const [selected, setSelected] = useState<Dataset | null>(null)

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['datasets'],
    queryFn: async () => {
      const res = await datasetsApi.list()
      return res.data
    },
  })

  const { data: detail } = useQuery({
    queryKey: ['dataset', selected?.id],
    queryFn: async () => {
      if (!selected) return null
      const res = await datasetsApi.get(selected.id)
      return res.data
    },
    enabled: !!selected,
  })

  const handleSelect = (dataset: Dataset) => {
    setSelected(dataset)
  }

  return (
    <AppLayout>
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2 flex items-center gap-3">
            <Database className="h-8 w-8 text-violet-400" />
            <span>
              Datasets <span className="gradient-text">Hub</span>
            </span>
          </h1>
          <p className="text-muted-foreground">
            Upload datasets for autonomous understanding, schema detection, and domain classification.
          </p>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
          {/* Left: Upload + List */}
          <div className="xl:col-span-1 space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <Upload className="h-5 w-5 text-violet-400" />
                  Upload
                </CardTitle>
                <CardDescription>Drag & drop or browse multiple files</CardDescription>
              </CardHeader>
              <CardContent>
                <DatasetUpload onUploadComplete={() => refetch()} />
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <Database className="h-5 w-5 text-blue-400" />
                  Your Datasets
                  {data && (
                    <span className="text-sm font-normal text-muted-foreground">
                      ({data.total})
                    </span>
                  )}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <DatasetList
                  datasets={data?.items ?? []}
                  isLoading={isLoading}
                  selectedId={selected?.id}
                  onSelect={handleSelect}
                />
              </CardContent>
            </Card>
          </div>

          {/* Right: Detail */}
          <div className="xl:col-span-2">
            {selected ? (
              <div className="space-y-6">
                <Card>
                  <CardHeader>
                    <CardTitle>{selected.name}</CardTitle>
                    <CardDescription>
                      {selected.original_filename} · Version {selected.version} ·{' '}
                      {selected.file_type.toUpperCase()}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    {detail?.understanding ? (
                      <DatasetMetadataPanel understanding={detail.understanding} />
                    ) : (
                      <p className="text-muted-foreground text-sm">
                        {selected.status === 'processing'
                          ? 'Analyzing dataset...'
                          : selected.status === 'failed'
                            ? `Error: ${selected.processing_error}`
                            : 'Loading metadata...'}
                      </p>
                    )}
                  </CardContent>
                </Card>

                {selected.status === 'analyzed' && (
                  <Card>
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2 text-lg">
                        <Table2 className="h-5 w-5 text-emerald-400" />
                        Data Preview
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <DatasetPreview datasetId={selected.id} />
                    </CardContent>
                  </Card>
                )}
              </div>
            ) : (
              <Card className="h-full min-h-[400px] flex items-center justify-center">
                <CardContent className="text-center py-16">
                  <Brain className="h-16 w-16 text-muted-foreground/30 mx-auto mb-4" />
                  <p className="text-lg font-medium mb-2">Select a dataset</p>
                  <p className="text-sm text-muted-foreground max-w-md">
                    Choose a dataset from the list to view AI-generated metadata, column analysis,
                    and data preview.
                  </p>
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </motion.div>
    </AppLayout>
  )
}
