interface ChatMessageProps {
  role: 'user' | 'assistant'
  content: string
}

export default function ChatMessage({ role, content }: ChatMessageProps) {
  const isUser = role === 'user'
  
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div className={`max-w-[80%] p-3 rounded-lg ${
        isUser 
          ? 'bg-accent-blue/20 border border-accent-blue/30' 
          : 'bg-bg-tertiary border border-border'
      }`}>
        {!isUser && (
          <div className="flex items-center gap-2 mb-2">
            <div className="w-6 h-6 rounded bg-accent-green/20 flex items-center justify-center">
              <span className="text-xs font-mono text-accent-green">OSL</span>
            </div>
            <span className="text-xs text-text-secondary">OSL · R</span>
          </div>
        )}
        <div className={`text-sm whitespace-pre-wrap ${isUser ? 'text-text-primary' : 'text-text-primary'}`}>
          {content}
        </div>
      </div>
    </div>
  )
}
