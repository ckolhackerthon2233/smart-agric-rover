"use client"

import { useEffect, useState } from 'react'
import CameraFeed from '../components/CameraFeed'
import RoverControl from '../components/RoverControl'
import SensorCard from '../components/SensorCard'

interface SensorData {
  id: number
  timestamp: string
  distance: number
  soil_moisture: number
  left_sensor: number
  right_sensor: number
  obstacle_status: string
}

export default function DashboardPage() {
  const [latest, setLatest] = useState<SensorData | null>(null)
  const [alerts, setAlerts] = useState<any[]>([])

  useEffect(() => {
    fetchLatest()
    fetchAlerts()
    const interval = setInterval(fetchLatest, 5000)
    return () => clearInterval(interval)
  }, [])

  async function fetchLatest() {
    const response = await fetch('/api/latest')
    if (response.ok) {
      const data = await response.json()
      setLatest(data)
    }
  }

  async function fetchAlerts() {
    const response = await fetch('/api/alerts')
    if (response.ok) {
      setAlerts(await response.json())
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 px-6 py-8">
      <div className="mx-auto max-w-7xl space-y-8">
        <header className="flex flex-col gap-4 rounded-3xl border border-slate-700 bg-slate-900/80 p-8 shadow-xl shadow-slate-900/40">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-emerald-300">Smart Agriculture Rover</p>
            <h1 className="mt-2 text-4xl font-semibold">Field Monitoring Dashboard</h1>
          </div>
          <p className="max-w-2xl text-slate-300">
            Live feed, soil moisture monitoring, obstacle detection and manual rover control for autonomous field operations.
          </p>
        </header>

        <section className="grid gap-6 xl:grid-cols-[1.5fr_1fr]">
          <div className="space-y-6">
            <div className="grid gap-4 sm:grid-cols-2">
              <SensorCard label="Distance" value={latest ? `${latest.distance.toFixed(1)} cm` : 'Loading'} />
              <SensorCard label="Soil Moisture" value={latest ? `${latest.soil_moisture}` : 'Loading'} />
              <SensorCard label="Left Sensor" value={latest ? `${latest.left_sensor}` : 'Loading'} />
              <SensorCard label="Right Sensor" value={latest ? `${latest.right_sensor}` : 'Loading'} />
            </div>

            <div className="rounded-3xl border border-slate-700 bg-slate-900/80 p-6">
              <h2 className="mb-4 text-2xl font-semibold">Alerts</h2>
              <ul className="space-y-3">
                {alerts.length === 0 ? (
                  <li className="text-slate-400">No active alerts.</li>
                ) : (
                  alerts.slice(0, 5).map((alert) => (
                    <li key={alert.id} className="rounded-2xl border border-slate-700 bg-slate-950/80 p-4">
                      <p className="font-semibold text-emerald-300">{alert.level}</p>
                      <p className="mt-1 text-slate-300">{alert.message}</p>
                      <p className="mt-2 text-xs uppercase text-slate-500">{new Date(alert.timestamp).toLocaleString()}</p>
                    </li>
                  ))
                )}
              </ul>
            </div>
          </div>

          <div className="space-y-6">
            <CameraFeed src="http://localhost:8000/api/camera/stream" />
            <RoverControl />
          </div>
        </section>
      </div>
    </main>
  )
}
