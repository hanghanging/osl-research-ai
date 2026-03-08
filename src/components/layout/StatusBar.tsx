export default function StatusBar() {
  return (
    <footer className="h-8 bg-bg-secondary border-t border-border flex items-center justify-between px-4 text-xs text-text-secondary">
      <div className="flex items-center gap-4">
        <span>OSL Research AI v2.0</span>
        <span className="text-border">|</span>
        <span>Data: {new Date().toISOString().slice(0, 10)}</span>
      </div>
      <div className="flex items-center gap-4">
        <span className="flex items-center gap-1">
          <span className="w-1.5 h-1.5 rounded-full bg-accent-green"></span>
          Connected
        </span>
      </div>
    </footer>
  )
}
