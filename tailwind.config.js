/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Warm, paper-like neutrals rather than pure cool greys.
        canvas: '#faf9f7',
        line: '#eceae6',
        ink: {
          50: '#f5f4f1',
          100: '#eceae6',
          200: '#dedbd4',
        },
        charcoal: {
          DEFAULT: '#23262e',
          light: '#474b55',
          muted: '#767b86',
          faint: '#9a9ea8',
        },
        accent: {
          50: '#f5f3ff',
          100: '#ede9fe',
          200: '#ddd6fe',
          300: '#c4b5fd',
          400: '#a78bfa',
          500: '#8b5cf6',
          600: '#7c3aed',
          700: '#6d28d9',
          800: '#5b21b6',
          900: '#4c1d95',
        },
      },
      fontFamily: {
        sans: [
          'Inter',
          'ui-sans-serif',
          'system-ui',
          '-apple-system',
          'Segoe UI',
          'Roboto',
          'Helvetica Neue',
          'Arial',
          'sans-serif',
        ],
        display: ['Fraunces', 'Georgia', 'ui-serif', 'serif'],
      },
      boxShadow: {
        card: '0 1px 2px 0 rgba(16, 24, 40, 0.03), 0 1px 1px 0 rgba(16, 24, 40, 0.04)',
        'card-hover': '0 6px 20px -6px rgba(16, 24, 40, 0.1), 0 2px 6px -2px rgba(16, 24, 40, 0.05)',
        pop: '0 12px 32px -8px rgba(16, 24, 40, 0.18)',
      },
      borderRadius: {
        xl: '0.875rem',
      },
    },
  },
  plugins: [],
}
