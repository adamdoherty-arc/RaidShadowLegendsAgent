/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Raid Shadow Legends inspired colors
        'rsl': {
          'dark': '#1a1a2e',
          'darker': '#0f0f1a',
          'purple': '#6b21a8',
          'gold': '#fbbf24',
          'blue': '#3b82f6',
          'green': '#22c55e',
          'red': '#ef4444',
        }
      }
    },
  },
  plugins: [],
}
