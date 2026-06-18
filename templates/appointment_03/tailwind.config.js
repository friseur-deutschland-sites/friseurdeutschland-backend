/** @type {import('tailwindcss').Config} */
// appointment_03 — Barbershop Klasik: navy-white-red vintage
module.exports = {
  content: ["./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        cream:    "#f8f5ef",   // warm off-white background
        sand:     "#eee9df",   // slightly darker off-white
        coffee:   "#0f1929",   // deep navy text
        terra:    "#9b2335",   // classic barbershop red
        terradark:"#7a1a28",   // darker red
      },
      fontFamily: {
        display: ["var(--font-display)", "serif"],
        body:    ["var(--font-body)", "sans-serif"],
      },
    },
  },
  plugins: [],
};
