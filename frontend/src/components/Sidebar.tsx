"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, Radio, Bookmark, Compass } from "lucide-react";
import clsx from "clsx";

const NAV_ITEMS = [
  { name: "Radar GitHub", href: "/radar", icon: Radio },
  { name: "Atelier ArXiv", href: "/atelier", icon: Compass },
  { name: "Favoris", href: "/favorites", icon: Bookmark },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed top-0 left-0 h-screen w-64 glass-panel border-y-0 border-l-0 rounded-none z-50 flex flex-col pt-8 pb-6 px-4">
      {/* Logo */}
      <div className="flex items-center gap-3 px-3 mb-10">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-primary to-blue-500 shadow-lg shadow-primary/30 flex items-center justify-center">
          <LayoutDashboard className="text-white w-5 h-5" />
        </div>
        <h1 className="text-xl font-bold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white to-muted">
          vanguard.ai
        </h1>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-2">
        <div className="text-xs font-semibold text-muted uppercase tracking-wider mb-4 px-3">
          Explore
        </div>
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href;
          const Icon = item.icon;

          return (
            <Link
              key={item.name}
              href={item.href}
              className={clsx(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-300 group relative overflow-hidden",
                isActive
                  ? "bg-accent text-primary font-medium"
                  : "text-muted hover:text-white hover:bg-white/5"
              )}
            >
              <Icon className={clsx("w-5 h-5 transition-colors", isActive ? "text-primary" : "text-muted group-hover:text-white")} />
              <span>{item.name}</span>
              {isActive && (
                <div className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-6 bg-primary rounded-r-full" />
              )}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="px-3 mt-auto">
        <div className="p-4 rounded-xl bg-gradient-to-br from-white/5 to-transparent border border-white/5 text-sm text-muted">
          <p className="font-medium text-white mb-1">PoC vanguard.ai</p>
          <p className="text-xs">Propulsé par Polars & Next.js</p>
        </div>
      </div>
    </aside>
  );
}
