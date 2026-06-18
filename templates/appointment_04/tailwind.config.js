/** @type {import('tailwindcss').Config} */
// appointment_04 — Nordic Doğal: sage green + warm linen + forest
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        cream:    "#f4f1eb",   // warm linen white
        sand:     "#e6e0d2",   // warm beige
        coffee:   "#2a3825",   // deep forest green (text)
        terra:    "#6b8f5e",   // sage accent
        terradark:"#4d6b42",   // darker sage
      },
      fontFamily: {
        display: ["var(--font-display)", "serif"],
        body:    ["var(--font-body)", "sans-serif"],
      },
    },
  },
  plugins: [],
};
