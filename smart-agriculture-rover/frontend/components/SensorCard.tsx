interface SensorCardProps {
  label: string
  value: string
}

export default function SensorCard({ label, value }: SensorCardProps) {
  return (
    <div className="rounded-3xl border border-slate-700 bg-slate-900/80 p-6">
      <p className="text-sm uppercase tracking-[0.24em] text-slate-500">{label}</p>
      <p className="mt-4 text-3xl font-semibold text-white">{value}</p>
    </div>
  )
}
