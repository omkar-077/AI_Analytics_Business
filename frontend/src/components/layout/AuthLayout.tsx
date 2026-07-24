import { motion } from 'framer-motion'
import { Brain, BarChart3, Sparkles } from 'lucide-react'

interface AuthLayoutProps {
  children: React.ReactNode
  title: string
  subtitle: string
}

export function AuthLayout({ children, title, subtitle }: AuthLayoutProps) {
  return (
    <div className="min-h-screen bg-mesh flex">
      {/* Left panel - branding */}
      <motion.div
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="hidden lg:flex lg:w-1/2 flex-col justify-center px-16 relative overflow-hidden"
      >
        <div className="absolute inset-0 bg-gradient-to-br from-violet-600/10 to-blue-600/10" />
        <div className="relative z-10">
          <div className="flex items-center gap-3 mb-8">
            <div className="p-3 rounded-xl bg-gradient-primary shadow-lg shadow-violet-500/30">
              <Brain className="h-8 w-8 text-white" />
            </div>
            <span className="text-2xl font-bold gradient-text">Agentic BI</span>
          </div>

          <h1 className="text-4xl font-bold mb-4 leading-tight">
            Autonomous Business
            <br />
            <span className="gradient-text">Intelligence Platform</span>
          </h1>

          <p className="text-muted-foreground text-lg mb-10 max-w-md">
            Multi-agent AI system that understands your data, generates dashboards,
            predicts outcomes, and delivers actionable business insights.
          </p>

          <div className="space-y-4">
            {[
              { icon: Sparkles, text: 'Agentic AI with 9 specialized agents' },
              { icon: BarChart3, text: 'Automatic dashboard & report generation' },
              { icon: Brain, text: 'Explainable AI with SHAP & RAG' },
            ].map(({ icon: Icon, text }, i) => (
              <motion.div
                key={text}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 + i * 0.1 }}
                className="flex items-center gap-3 text-sm text-muted-foreground"
              >
                <div className="p-2 rounded-lg bg-white/5 border border-white/10">
                  <Icon className="h-4 w-4 text-violet-400" />
                </div>
                {text}
              </motion.div>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Right panel - form */}
      <div className="flex-1 flex items-center justify-center p-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="w-full max-w-md"
        >
          <div className="lg:hidden flex items-center gap-2 mb-8 justify-center">
            <Brain className="h-6 w-6 text-violet-400" />
            <span className="text-xl font-bold gradient-text">Agentic BI</span>
          </div>

          <div className="mb-8 text-center lg:text-left">
            <h2 className="text-2xl font-bold mb-2">{title}</h2>
            <p className="text-muted-foreground">{subtitle}</p>
          </div>

          {children}
        </motion.div>
      </div>
    </div>
  )
}
