import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "NaviCare AI - powered by Prompt & Prejudice",
  description: "AI-powered discharge summary assistant for healthcare professionals",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
