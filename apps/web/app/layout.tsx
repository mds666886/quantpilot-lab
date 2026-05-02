import type { Metadata } from "next";
import Link from "next/link";
import { Activity, BookOpen, GitBranch, LayoutDashboard } from "lucide-react";
import "./globals.css";

export const metadata: Metadata = {
  title: "QuantPilot Lab",
  description: "AI-native Quant Research Workbench"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body className="terminal-grid">
        <header className="sticky top-0 z-40 border-b border-line bg-terminal/80 backdrop-blur-xl">
          <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
            <Link href="/" className="flex items-center gap-2 text-sm font-semibold tracking-wide text-slate-100">
              <Activity className="h-5 w-5 text-mint" />
              QuantPilot Lab
            </Link>
            <nav className="flex items-center gap-2 text-sm text-slate-300">
              <Link className="flex items-center gap-1 rounded-md px-3 py-2 hover:bg-white/5" href="/workspace">
                <LayoutDashboard className="h-4 w-4" />
                Workspace
              </Link>
              <Link className="flex items-center gap-1 rounded-md px-3 py-2 hover:bg-white/5" href="/about">
                <BookOpen className="h-4 w-4" />
                About
              </Link>
              <a className="hidden items-center gap-1 rounded-md px-3 py-2 hover:bg-white/5 sm:flex" href="https://github.com/" target="_blank">
                <GitBranch className="h-4 w-4" />
                Open Source
              </a>
            </nav>
          </div>
        </header>
        {children}
      </body>
    </html>
  );
}

