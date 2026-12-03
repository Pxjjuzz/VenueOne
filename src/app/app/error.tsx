"use client";

import { CloudOff, RotateCw } from "lucide-react";

// A failed server render used to leave the shell empty with no explanation.
// Every screen under /app now lands here instead, inside the same frame, so the
// tab bar keeps working and the person knows the problem is on our side.
export default function AppError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="flex min-h-[75dvh] flex-col items-center justify-center px-6 text-center">
      <span className="grid h-14 w-14 place-items-center rounded-full bg-surface text-muted shadow-[var(--shadow-sm)]">
        <CloudOff className="h-6 w-6" aria-hidden="true" />
      </span>
      <h1 className="mt-5 text-[1.4rem] font-semibold leading-tight tracking-[-0.03em] text-foreground">
        This screen did not load
      </h1>
      <p className="mt-2 max-w-xs text-[0.85rem] leading-relaxed text-muted">
        Venues and availability are checked live. Try again in a moment. If it keeps
        failing, the problem is on our side, not on your phone.
      </p>
      <button
        type="button"
        onClick={reset}
        className="mt-6 inline-flex h-12 items-center gap-2 rounded-full bg-primary px-6 text-sm font-semibold text-white transition-transform active:scale-[0.98] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--focus)]"
      >
        <RotateCw className="h-4 w-4" aria-hidden="true" />
        Try again
      </button>
      {error.digest ? (
        <p className="mt-5 text-[0.68rem] tabular text-muted/80">
          Reference {error.digest}
        </p>
      ) : null}
    </div>
  );
}
