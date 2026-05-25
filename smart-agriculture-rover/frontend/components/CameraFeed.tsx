interface CameraFeedProps {
  src: string
}

export default function CameraFeed({ src }: CameraFeedProps) {
  return (
    <div className="rounded-3xl border border-slate-700 bg-slate-900/80 p-6">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-2xl font-semibold">Live Camera Feed</h2>
        <span className="rounded-full bg-emerald-500 px-3 py-1 text-sm font-medium text-slate-950">Live</span>
      </div>
      <div className="overflow-hidden rounded-3xl border border-slate-700 bg-black">
        <img src={src} alt="Camera stream" className="w-full h-auto object-cover" />
      </div>
    </div>
  )
}
