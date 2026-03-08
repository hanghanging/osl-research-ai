interface GlowButtonProps {
  children: React.ReactNode
  onClick?: () => void
  disabled?: boolean
  variant?: 'primary' | 'secondary'
}

export default function GlowButton({ children, onClick, disabled, variant = 'primary' }: GlowButtonProps) {
  const baseClass = variant === 'primary' 
    ? 'bg-accent-green/10 border-accent-green/50 text-accent-green hover:bg-accent-green/20'
    : 'bg-bg-tertiary border-border text-text-primary hover:border-accent-green/50 hover:text-accent-green'
  
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`px-4 py-2 rounded-lg border transition-all duration-200 font-medium
        ${baseClass}
        ${disabled ? 'opacity-50 cursor-not-allowed' : 'hover:shadow-[0_0_20px_rgba(0,255,136,0.2)]'}
      `}
    >
      {children}
    </button>
  )
}
