/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        f1red: '#E8002D',
        f1dark: '#0F0F0F',
        f1gray: '#1A1A1A',
        f1card: '#242424',
        f1border: '#2E2E2E',
      },
      fontFamily: {
        f1: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}