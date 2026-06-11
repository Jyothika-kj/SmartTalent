export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          navy: '#000613',
          dark: '#001f3f',
        },
        secondary: {
          teal: '#006b58',
          mint: '#1ABC9C',
          light: '#6cf7d4',
        },
        bg: '#f8f9fa',
        border: '#c4c6cf',
      },
      fontFamily: {
        body: 'Inter, sans-serif',
        heading: 'Manrope, sans-serif',
      },
      borderRadius: {
        xl: '16px',
      },
      boxShadow: {
        card: '0 2px 8px rgba(0, 0, 0, 0.06)',
      },
    },
  },
  plugins: [],
}
