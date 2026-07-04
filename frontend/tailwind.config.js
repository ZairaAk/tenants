/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        status: {
          paid: '#22c55e',
          partial: '#eab308',
          pending: '#ef4444',
          vacant: '#9ca3af',
        },
      },
      fontSize: {
        body: ['1.125rem', { lineHeight: '1.75rem' }],
        heading: ['1.5rem', { lineHeight: '2rem' }],
        title: ['2rem', { lineHeight: '2.5rem' }],
      },
    },
  },
  plugins: [],
};
