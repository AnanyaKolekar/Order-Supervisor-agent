import type { Metadata } from "next";
import { Geist } from "next/font/google";
import "./globals.css";
import { Providers } from "@/components/providers";
import { Sidebar } from "@/components/layout/sidebar";
import { Toast } from "@/components/layout/toast";

const geist = Geist({ subsets: ["latin"], variable: "--font-geist" });

export const metadata: Metadata = {
  title: "Order Supervisor AI",
  description: "AI-powered order supervision platform with Temporal workflows",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${geist.variable} min-h-screen bg-slate-50 font-sans antialiased dark:bg-slate-950`}>
        <Providers>
          <Sidebar />
          <main className="md:pl-64">
            <div className="mx-auto max-w-7xl p-6 pt-16 md:pt-6">{children}</div>
          </main>
          <Toast />
        </Providers>
      </body>
    </html>
  );
}
