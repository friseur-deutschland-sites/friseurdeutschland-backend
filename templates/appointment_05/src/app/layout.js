import { DM_Serif_Display, Space_Grotesk } from "next/font/google";
import "./globals.css";
import siteData from "../data/site-data.json";

const displayFont = DM_Serif_Display({ weight: "400", subsets: ["latin"], variable: "--font-display" });
const bodyFont   = Space_Grotesk({ subsets: ["latin"], variable: "--font-body" });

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
