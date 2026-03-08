import { useRef, useEffect } from 'react'
import Sidebar from '../components/layout/Sidebar'
import TopBar from '../components/layout/TopBar'
import StatusBar from '../components/layout/StatusBar'
import ChatMessage from '../components/chat/ChatMessage'
import ChatInput from '../components/chat/ChatInput'
import StreamingText from '../components/chat/StreamingText'
import TerminalCard from '../components/ui/TerminalCard'
import { useChat } from '../hooks/useChat'

export default function Terminal() {
  const { messages, streamedText, isStreaming, sendMessage, clearMessages } = useChat()
  const chatRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (chatRef.current) {
      chatRef.current.scrollTop = chatRef.current.scrollHeight
    }
  }, [messages, streamedText])

  return (
    <div className="h-screen flex flex-col">
      <TopBar />
      <div className="flex-1 flex overflow-hidden">
        <Sidebar />
        <main className="flex-1 flex">
          <div className="flex-[7] flex flex-col border-r border-border">
            <div className="p-4 border-b border-border flex items-center justify-between">
              <h1 className="font-mono text-lg">Research Terminal</h1>
              <button onClick={clearMessages} className="text-xs text-text-secondary hover:text-accent-red">
                Clear Chat
              </button>
            </div>
            
            <div ref={chatRef} className="flex-1 overflow-auto p-4 space-y-4">
              {messages.map((msg) => (
                <ChatMessage key={msg.id} role={msg.role} content={msg.content} />
              ))}
              {isStreaming && streamedText && (
                <ChatMessage role="assistant" content={streamedText} />
              )}
              {messages.length === 0 && !isStreaming && (
                <div className="text-center text-text-secondary py-8">
                  <p className="mb-4">Ask me about the market...</p>
                  <div className="flex flex-wrap justify-center gap-2">
                    {["BTC setup", "Risk check", "Funding rates"].map((q) => (
                      <button
                        key={q}
                        onClick={() => sendMessage(q)}
                        className="px-3 py-1 text-xs bg-bg-tertiary rounded hover:bg-accent-green/10 hover:text-accent-green transition-colors"
                      >
                        {q}
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>
            
            <ChatInput onSend={sendMessage} isStreaming={isStreaming} />
          </div>
          
          <div className="flex-[3] p-4 overflow-auto">
            <TerminalCard title="Context">
              <div className="space-y-4">
                <div>
                  <label className="block text-xs text-text-secondary mb-2">Position Context</label>
                  <textarea
                    className="input-dark w-full h-24 resize-none"
                    placeholder="Enter your position details..."
                  />
                </div>
                <div>
                  <label className="block text-xs text-text-secondary mb-2">Watchlist</label>
                  <div className="space-y-1">
                    {['BTC', 'ETH', 'SOL'].map(s => (
                      <div key={s} className="flex items-center justify-between text-sm py-1 px-2 bg-bg-tertiary rounded">
                        <span>{s}/USD</span>
                        <span className="text-accent-green">+2.34%</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </TerminalCard>
          </div>
        </main>
      </div>
      <StatusBar />
    </div>
  )
}
