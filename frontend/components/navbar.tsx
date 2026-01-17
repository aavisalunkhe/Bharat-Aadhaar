"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"

const links = [
  { href: "/", label: "Dashboard" },
  { href: "/insights", label: "Insights" },
  { href: "/forecast", label: "Forecasting" },
  { href: "/anomalies", label: "Anomalies" },
  { href: "/optimize", label: "Optimize" },
]

export function Navbar() {
  const pathname = usePathname()
  return (
    <header className="border-b bg-white sticky top-0 z-50">
      <div className="container mx-auto px-4 py-3 flex items-center justify-between">
        <Link href="/" className="text-xl font-semibold tracking-tight">
          Bharat Aadhaar
        </Link>
        <nav className="flex gap-6">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={cn(
                "text-sm font-medium transition-colors hover:text-black",
                pathname === link.href ? "text-black" : "text-neutral-500",
              )}
            >
              {link.label}
            </Link>
          ))}
        </nav>
        <div className="w-[100px]" />
      </div>
    </header>
  )
}
