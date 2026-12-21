
import { useCallback, useEffect, useState } from 'react'
import api from './lib/api'

type ServiceStatus = 'checking' | 'healthy' | 'unavailable'

interface HealthResponse {
  status: string
  service?: string
  database?: string
}

interface StatusCardProps {
  title: string
  status: ServiceStatus
  description: string
}

function StatusCard({ title, status, description }: StatusCardProps) {
  const statusStyles = {
    checking: 'bg-amber-100 text-amber-700',
    healthy: 'bg-emerald-100 text-emerald-700',
    unavailable: 'bg-red-100 text-red-700',
  }

  const labels = {
    checking: 'Checking',
    healthy: 'Healthy',
    unavailable: 'Unavailable',
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
      <p className="text-sm font-medium text-slate-500">{title}</p>

      <div className="mt-4 flex items-center justify-between">
        <span className="text-xl font-semibold text-slate-900">
          {labels[status]}
        </span>

        <span className={`rounded-full px-3 py-1 text-xs font-semibold ${statusStyles[status]}`}>
          {status === 'healthy' ? '●' : '●'} {labels[status]}
        </span>
      </div>

      <p className="mt-3 text-sm text-slate-500">{description}</p>
    </div>
  )
}

function App() {
  const [apiStatus, setApiStatus] = useState<ServiceStatus>('checking')
  const [dbStatus, setDbStatus] = useState<ServiceStatus>('checking')
  const [lastChecked, setLastChecked] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const checkHealth = useCallback(async () => {
    setLoading(true)

    setApiStatus('checking')
    setDbStatus('checking')

    const [apiResult, dbResult] = await Promise.allSettled([
      api.get<HealthResponse>('/health'),
      api.get<HealthResponse>('/health/db'),
    ])

    setApiStatus(
      apiResult.status === 'fulfilled' &&
      apiResult.value.data.status === 'healthy'
        ? 'healthy'
        : 'unavailable',
    )

    setDbStatus(
      dbResult.status === 'fulfilled' &&
      dbResult.value.data.status === 'healthy'
        ? 'healthy'
        : 'unavailable',
    )

    setLastChecked(new Date().toLocaleTimeString())
    setLoading(false)
  }, [])

  useEffect(() => {
    void checkHealth()
  }, [checkHealth])

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">OpsPilot</h1>
            <p className="mt-1 text-sm text-slate-500">
              Enterprise Operations Platform
            </p>
          </div>

          <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
            Development
          </span>
        </div>
      </header>

      <section className="mx-auto max-w-6xl px-6 py-10">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-semibold">System Overview</h2>
            <p className="mt-2 text-sm text-slate-500">
              Monitor the health of your OpsPilot infrastructure.
            </p>
          </div>

          <button
            onClick={() => void checkHealth()}
            disabled={loading}
            className="rounded-lg bg-slate-900 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-slate-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? 'Checking...' : 'Refresh Status'}
          </button>
        </div>

        <div className="mt-8 grid gap-5 md:grid-cols-2">
          <StatusCard
            title="Backend API"
            status={apiStatus}
            description="FastAPI application availability"
          />

          <StatusCard
            title="PostgreSQL Database"
            status={dbStatus}
            description="Database connectivity and query execution"
          />
        </div>

        <div className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
          <h3 className="font-semibold">Environment Information</h3>

          <div className="mt-5 grid gap-5 sm:grid-cols-2">
            <div>
              <p className="text-xs text-slate-500">Backend URL</p>
              <p className="mt-1 text-sm font-medium">
                http://localhost:8000
              </p>
            </div>

            <div>
              <p className="text-xs text-slate-500">Last checked</p>
              <p className="mt-1 text-sm font-medium">
                {lastChecked ?? 'Not checked yet'}
              </p>
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}

export default App
