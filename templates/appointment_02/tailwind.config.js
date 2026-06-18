/** @type {import('tailwindcss').Config} */
// appointment_02 — Lüks & Premium: obsidian-gold dark theme
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        cream:    "#181510",   // dark background
        sand:     "#242018",   // card / section backgrounds
        coffee:   "#f0e8d5",   // primary text (warm cream)
        terra:    "#c9a252",   // gold accent
        terradark:"#a07b30",   // darker gold
      },
      fontFamily: {
        display: ["var(--font-display)", "serif"],
        body:    ["var(--font-body)", "sans-serif"],
      },
    },
  },
  plugins: [],
};
