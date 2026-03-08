import type { Config } from 'tailwindcss'

export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'bg-primary': '#080C12',
        'bg-secondary': '#0D1117',
        'bg-tertiary': '#141B24',
        'border': '#1E2A38',
        'text-primary': '#E8F0FE',
        'text-secondary': '#8B9BB4',
        'accent-green': '#00FF88',
        'accent-red': '#FF4D6D',
        'accent-gold': '#FFD700',
        'accent-blue': '#4D8FFF',
      },
      fontFamily: {
        mono: ['Share Tech Mono', 'JetBrains Mono', 'monospace'],
        sans: ['Inter', 'sans-serif'],
        data: ['JetBrains Mono', 'monospace'],
      },
    },
  },
  plugins: [],
} satisfies Config
