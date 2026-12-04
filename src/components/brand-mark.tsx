import Link from "next/link";
import { cn } from "@/lib/cn";

export function BrandMark({ className, href = "/", compact = false }: { className?: string; href?: string; compact?: boolean }) {
  return <Link href={href} className={cn("brand-lockup", className)} aria-label="VenueOne home">
    <svg className="brand-symbol" viewBox="0 0 48 48" fill="none" aria-hidden="true"><path d="M5 8h11l8 23L32 8h11L29 43H19Z" fill="currentColor"/><path d="M24 3h9v19l-9 22Z" fill="var(--accent)"/><path d="M24 3h9l-9 9Z" fill="currentColor"/></svg>
    {compact ? null : <span className="brand-wordmark">venue<span>one</span></span>}
  </Link>;
}
