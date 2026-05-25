import { useState } from 'react'

const commands = [
  { label: 'Forward', endpoint: '/api/rover/forward' },
  { label: 'Backward', endpoint: '/api/rover/back' },
  { label: 'Left', endpoint: '/api/rover/left' },
  { label: 'Right', endpoint: '/api/rover/right' },
  { label: 'Stop', endpoint: '/api/rover/stop' },
]

export default function RoverControl() {
  const [status, setStatus] = useState('Ready')

  async function sendCommand(endpoint: string) {
    setStatus('Sending...')
    const response = await fetch(endpoint, { method: 'POST' })
    if (response.ok) {
      setStatus('Command sent')
    } else {
      setStatus('Failed to send')
    }
    setTimeout(() => setStatus('Ready'), 1200)
  }

  return (
    <div className="rounded-3xl border border-slate-700 bg-slate-900/80 p-6">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold">Rover Control</h2>
          <p className="text-sm text-slate-400">Manual commands sent to Arduino over serial.</p>
        </div>
        <span className="rounded-full bg-slate-800 px-3 py-1 text-sm text-slate-200">{status}</span>
      </div>
      <div className="grid gap-3 sm:grid-cols-3">
        {commands.map((command) => (
          <button
            key={command.label}
            className="rounded-2xl bg-emerald-500 px-4 py-4 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400"
            onClick={() => sendCommand(command.endpoint)}
          >
            {command.label}
          </button>
        ))}
      </div>
    </div>
  )
}
