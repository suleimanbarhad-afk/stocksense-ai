/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        background: { light: '#f8fafc', dark: '#0f172a' },
        surface: { light: '#ffffff', dark: '#1e293b' },
        border: { light: '#e2e8f0', dark: '#334155' },
        primary: { DEFAULT: '#2563eb', hover: '#1d4ed8', muted: '#60a5fa' },
        success: { DEFAULT: '#10b981', muted: '#34d399' },
        danger: { DEFAULT: '#ef4444', muted: '#f87171' },
        warning: { DEFAULT: '#f59e0b', muted: '#fbbf24' },
        text: { primary: '#0f172a', secondary: '#475569', muted: '#94a3b8', inverted: '#f1f5f9' },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Menlo', 'monospace'],
      },
    },
  },
  plugins: [],
}