import type { Metadata } from "next";
import Link from "next/link";
import { WifiOff } from "lucide-react";

export const metadata: Metadata = { title: "Offline" };

export default function OfflinePage() {
  return (
    <div className="app-surface flex min-h-dvh flex-col items-center justify-center bg-background px-6 text-center">
      <span className="grid h-14 w-14 place-items-center rounded-full bg-surface text-muted shadow-[var(--shadow-sm)]">
        <WifiOff className="h-6 w-6" aria-hidden="true" />
      </span>
      <h1 className="mt-5 text-[1.4rem] font-semibold leading-tight tracking-[-0.03em] text-foreground">
        You are offline
      </h1>
      <p className="mt-2 max-w-xs text-[0.85rem] leading-relaxed text-muted">
        Venue availability is checked live, so bookings need a connection. Reconnect and
        try again.
      </p>
      <Link
        href="/app"
        className="mt-6 inline-flex h-12 items-center rounded-full bg-primary px-6 text-sm font-semibold text-white transition-transform active:scale-[0.98] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--focus)]"
      >
        Try again
      </Link>
    </div>
  );
}
