/** @type {import('tailwindcss').Config} */
// appointment_05 — Minimal Siyah-Beyaz: editorial monochrome
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        cream:    "#ffffff",   // pure white
        sand:     "#f4f4f4",   // light grey sections
        coffee:   "#111111",   // near black text & dark bg
        terra:    "#888888",   // mid-grey accent
        terradark:"#555555",   // darker grey
      },
      fontFamily: {
        display: ["var(--font-display)", "serif"],
        body:    ["var(--font-body)", "sans-serif"],
      },
    },
  },
  plugins: [],
};
