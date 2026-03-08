import { useState, useCallback, useRef } from 'react'
import { useChatStore } from '../store'

export function useChat() {
  const [isStreaming, setIsStreaming] = useState(false)
  const [streamedText, setStreamedText] = useState('')
  const { messages, addMessage, clearMessages } = useChatStore()
  const abortRef = useRef<AbortController | null>(null)

  const sendMessage = useCallback(async (content: string) => {
    const userMsg = {
      id: `user-${Date.now()}`,
      role: 'user' as const,
      content,
      timestamp: Date.now(),
    }
    addMessage(userMsg)
    setIsStreaming(true)
    setStreamedText('')

    try {
      const response = await fetch('/api/chat/message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: content, history: messages }),
      })

      if (!response.ok) throw new Error('Failed to get response')

      const reader = response.body?.getReader()
      if (!reader) throw new Error('No reader')

      const decoder = new TextDecoder()
      let fullText = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const text = decoder.decode(value)
        const lines = text.split('\n')
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6)
            if (data === '[DONE]') {
              setIsStreaming(false)
              addMessage({
                id: `assistant-${Date.now()}`,
                role: 'assistant',
                content: fullText,
                timestamp: Date.now(),
              })
              return
            }
            fullText += data + ' '
            setStreamedText(fullText)
          }
        }
      }
    } catch (error) {
      console.error('Chat error:', error)
    } finally {
      setIsStreaming(false)
    }
  }, [messages, addMessage])

  return {
    messages,
    streamedText,
    isStreaming,
    sendMessage,
    clearMessages,
  }
}
