import Link from 'next/link'

export default function HomePage() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 px-6 py-12">
      <div className="mx-auto max-w-4xl rounded-3xl border border-slate-700 bg-slate-900/80 p-10 shadow-2xl shadow-slate-900/30">
        <h1 className="text-4xl font-semibold">Smart Agriculture Rover</h1>
        <p className="mt-4 max-w-2xl text-slate-300">
          Monitor soil moisture, obstacles, and live camera analytics from the field.
        </p>

        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          <Link href="/dashboard" className="rounded-2xl bg-emerald-500 px-5 py-4 text-center font-semibold text-slate-950 shadow hover:bg-emerald-400">
            Open Dashboard
          </Link>
          <a href="http://localhost:8000/api/camera/stream" target="_blank" rel="noreferrer" className="rounded-2xl border border-slate-700 px-5 py-4 text-center font-semibold text-slate-100 hover:bg-slate-800">
            Open Camera Stream
          </a>
        </div>
      </div>
    </main>
  )
}
