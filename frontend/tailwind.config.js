/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        agri: {
          dark: '#0B1A12',
          card: '#13281C',
          border: '#1E3E2B',
          primary: '#10B981',
          accent: '#059669',
          gold: '#F59E0B',
          earth: '#D97706',
          sky: '#38BDF8',
          sand: '#FDE68A'
        }
      },
      fontFamily: {
        sans: ['Plus Jakarta Sans', 'Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
