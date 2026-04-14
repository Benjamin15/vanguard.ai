import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { QueryProvider } from "@/providers/QueryProvider";
import { Sidebar } from "@/components/Sidebar";

const inter = Inter({ subsets: ["latin"], display: "swap", variable: "--font-sans" });

export const metadata: Metadata = {
  title: "vanguard.ai - AI Tech Watch",
  description: "Monitor emerging open-source AI projects and ArXiv papers for implementation opportunities.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="fr" className={`${inter.variable}`} suppressHydrationWarning>
      <body className="antialiased">
        <QueryProvider>
          <div className="flex min-h-screen">
            <Sidebar />
            <main className="flex-1 ml-64 p-8 relative">
              {children}
            </main>
          </div>
        </QueryProvider>
      </body>
    </html>
  );
}
