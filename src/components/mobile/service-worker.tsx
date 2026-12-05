"use client";

import { useEffect, useState } from "react";

export function ServiceWorker() {
  const [updateReady, setUpdateReady] = useState(false);
  useEffect(() => {
    if (!("serviceWorker" in navigator)) return;
    let registration: ServiceWorkerRegistration | undefined;
    let disposed = false;
    let controlled = Boolean(navigator.serviceWorker.controller);
    let lastCheck = 0;
    const checkUpdate = () => {
      if (document.visibilityState !== "visible" || Date.now() - lastCheck < 60_000) return;
      lastCheck = Date.now();
      void registration?.update().catch(() => undefined);
    };
    const controllerChanged = () => {
      if (controlled) setUpdateReady(true);
      controlled = true;
    };
    const register = async () => {
      try {
        registration = await navigator.serviceWorker.register("/sw.js", { scope: "/", updateViaCache: "none" });
        if (!disposed) checkUpdate();
      } catch {
        // Browsing remains available when worker registration is unavailable.
      }
    };
    if (document.readyState === "complete") register();
    else window.addEventListener("load", register, { once: true });
    navigator.serviceWorker.addEventListener("controllerchange", controllerChanged);
    document.addEventListener("visibilitychange", checkUpdate);
    window.addEventListener("online", checkUpdate);
    window.addEventListener("focus", checkUpdate);
    return () => {
      disposed = true;
      window.removeEventListener("load", register);
      navigator.serviceWorker.removeEventListener("controllerchange", controllerChanged);
      document.removeEventListener("visibilitychange", checkUpdate);
      window.removeEventListener("online", checkUpdate);
      window.removeEventListener("focus", checkUpdate);
    };
  }, []);

  return updateReady ? <div role="status" className="fixed right-4 bottom-[calc(7rem+env(safe-area-inset-bottom))] left-4 z-[70] mx-auto flex max-w-sm items-center justify-between gap-4 rounded-2xl border border-border bg-surface p-4 text-sm shadow-lg"><span>A new version is ready.</span><button type="button" onClick={() => window.location.reload()} className="min-h-11 rounded-full bg-primary px-5 font-semibold text-white">Refresh</button></div> : null;
}
