interface TerminalCardProps {
  children: React.ReactNode
  title?: string
}

export default function TerminalCard({ children, title }: TerminalCardProps) {
  return (
    <div className="card">
      {title && (
        <div className="mb-4 pb-2 border-b border-border">
          <h3 className="font-mono text-sm text-text-secondary">{title}</h3>
        </div>
      )}
      {children}
    </div>
  )
}
