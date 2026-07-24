import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Brain,
  LogOut,
  Upload,
  BarChart3,
  Sparkles,
  TrendingUp,
  Database,
  Bell,
  Settings,
  ArrowRight,
} from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { useAuth } from '@/contexts/AuthContext'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { datasetsApi } from '@/lib/datasets'
import { api } from '@/lib/api'

export default function DashboardPage() {
  const { user, logout } = useAuth()

  const { data: datasets, isLoading: datasetsLoading } = useQuery({
    queryKey: ['datasets'],
    queryFn: async () => {
      const res = await datasetsApi.list(1, 5)
      return res.data
    },
  })

  const { data: agents } = useQuery({
    queryKey: ['agents'],
    queryFn: async () => {
      const res = await api.get('/agents')
      return res.data as Array<{ name: string; status: string; phase?: string }>
    },
  })

  const datasetCount = datasets?.total ?? 0

  const stats = [
    { label: 'Datasets', value: String(datasetCount), icon: Database, color: 'text-violet-400' },
    { label: 'Dashboards', value: '0', icon: BarChart3, color: 'text-blue-400' },
    { label: 'Predictions', value: '0', icon: TrendingUp, color: 'text-emerald-400' },
    {
      label: 'Agents Active',
      value: String(agents?.filter((a) => a.status === 'active').length ?? 1),
      icon: Sparkles,
      color: 'text-amber-400',
    },
  ]

  return (
    <div className="min-h-screen bg-mesh">
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-lg bg-gradient-primary">
              <Brain className="h-5 w-5 text-white" />
            </div>
            <span className="font-bold gradient-text text-lg">Agentic BI</span>
          </div>

          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon">
              <Bell className="h-5 w-5" />
            </Button>
            <Button variant="ghost" size="icon">
              <Settings className="h-5 w-5" />
            </Button>
            <div className="flex items-center gap-3 pl-4 border-l border-white/10">
              <div className="text-right hidden sm:block">
                <p className="text-sm font-medium">{user?.full_name}</p>
                <p className="text-xs text-muted-foreground capitalize">{user?.role}</p>
              </div>
              <Button variant="ghost" size="icon" onClick={() => logout()}>
                <LogOut className="h-5 w-5" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-3xl font-bold mb-2">
            Welcome back, <span className="gradient-text">{user?.full_name?.split(' ')[0]}</span>
          </h1>
          <p className="text-muted-foreground">
            Your autonomous business intelligence platform is ready. Upload datasets to begin analysis.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {stats.map((stat, i) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
            >
              <Card>
                <CardContent className="pt-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-muted-foreground">{stat.label}</p>
                      {datasetsLoading && stat.label === 'Datasets' ? (
                        <Skeleton className="h-9 w-12 mt-1" />
                      ) : (
                        <p className="text-3xl font-bold mt-1">{stat.value}</p>
                      )}
                    </div>
                    <div className={`p-3 rounded-xl bg-white/5 ${stat.color}`}>
                      <stat.icon className="h-6 w-6" />
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.4 }}
            className="lg:col-span-2"
          >
            <Card className="h-full">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="h-5 w-5 text-violet-400" />
                  Upload Dataset
                </CardTitle>
                <CardDescription>
                  Drag and drop CSV, Excel, JSON, PDF, or TXT files to start autonomous analysis
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Link to="/datasets">
                  <div className="border-2 border-dashed border-white/20 rounded-xl p-12 text-center hover:border-violet-500/50 transition-colors cursor-pointer group">
                    <Upload className="h-12 w-12 text-muted-foreground mx-auto mb-4 group-hover:text-violet-400 transition-colors" />
                    <p className="text-lg font-medium mb-2">Go to Datasets Hub</p>
                    <p className="text-sm text-muted-foreground mb-4">
                      Upload, preview, and analyze your data with the Dataset Understanding Agent
                    </p>
                    <Button variant="outline" className="gap-2">
                      Open Datasets <ArrowRight className="h-4 w-4" />
                    </Button>
                  </div>
                </Link>

                {datasets && datasets.items.length > 0 && (
                  <div className="mt-6">
                    <p className="text-sm font-medium mb-3">Recent Datasets</p>
                    <div className="space-y-2">
                      {datasets.items.slice(0, 3).map((ds) => (
                        <Link
                          key={ds.id}
                          to="/datasets"
                          className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/10 hover:border-violet-500/30 transition-colors"
                        >
                          <div className="flex items-center gap-3">
                            <Database className="h-4 w-4 text-violet-400" />
                            <span className="text-sm">{ds.name}</span>
                          </div>
                          <span className="text-xs text-muted-foreground capitalize">
                            {ds.dataset_domain ?? ds.status}
                          </span>
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.5 }}
          >
            <Card className="h-full">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Sparkles className="h-5 w-5 text-amber-400" />
                  Agent Pipeline
                </CardTitle>
                <CardDescription>Multi-agent system status</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3 max-h-80 overflow-y-auto pr-2">
                  {(agents ?? []).map((agent) => (
                    <div
                      key={agent.name}
                      className="flex items-center justify-between p-3 rounded-lg bg-white/5 border border-white/5"
                    >
                      <div>
                        <p className="text-sm font-medium capitalize">
                          {agent.name.replace(/_/g, ' ')}
                        </p>
                        <p className="text-xs text-muted-foreground">{agent.phase ?? '—'}</p>
                      </div>
                      <span
                        className={`text-xs px-2 py-1 rounded-full border ${
                          agent.status === 'active'
                            ? 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30'
                            : 'bg-white/10 text-muted-foreground border-white/10'
                        }`}
                      >
                        {agent.status === 'active' ? 'Active' : 'Planned'}
                      </span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>
      </main>
    </div>
  )
}
