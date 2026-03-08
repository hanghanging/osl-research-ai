interface StreamingTextProps {
  text: string
}

export default function StreamingText({ text }: StreamingTextProps) {
  return (
    <div className="whitespace-pre-wrap">
      {text}
      <span className="inline-block w-2 h-4 bg-accent-green/50 animate-pulse ml-1"></span>
    </div>
  )
}
