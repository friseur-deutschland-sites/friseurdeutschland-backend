import { Lora, Inter } from "next/font/google";
import "./globals.css";
import siteData from "../data/site-data.json";

const displayFont = Lora({ subsets: ["latin"], variable: "--font-display" });
const bodyFont   = Inter({ subsets: ["latin"], variable: "--font-body" });

export const metadata = {
  title: siteData.seo?.title || siteData.salon?.name,
  description: siteData.seo?.description || "",
};

export default function RootLayout({ children }) {
  return (
    <html lang="de" className={`${displayFont.variable} ${bodyFont.variable}`}>
      <body className="bg-cream text-coffee antialiased">{children}</body>
    </html>
  );
}
