"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useRef, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { Building2, CalendarDays, Compass, House, Trees, UserRound } from "lucide-react";

export function GlassDock({ app = false }: { app?: boolean }) {
  const pathname = usePathname();
  const router = useRouter();
  const reduce = useReducedMotion();
  const nav = useRef<HTMLElement>(null);
  const gesture = useRef<{ x: number; dragged: boolean } | null>(null);
  const suppressClick = useRef(false);
  const [hover, setHover] = useState<number | null>(null);
  const [drag, setDrag] = useState<number | null>(null);
  const tabs = app ? [
    { href: "/app", label: "Explore", icon: Compass },
    { href: "/app/bookings", label: "Bookings", icon: CalendarDays },
    { href: "/app/account", label: "Account", icon: UserRound },
  ] : [
    { href: "/", label: "Home", icon: House },
    { href: "/halls", label: "Halls", icon: Building2 },
    { href: "/grounds", label: "Grounds", icon: Trees },
    { href: "/dashboard/bookings", label: "Bookings", icon: CalendarDays },
    { href: "/dashboard", label: "Account", icon: UserRound },
  ];
  let active = tabs.findIndex(tab => tab.href === pathname);
  if (active < 0) active = tabs.findIndex(tab => tab.href !== "/" && tab.href !== "/app" && pathname.startsWith(tab.href + "/"));
  const position = drag ?? hover ?? (active < 0 ? 0 : active);
  const progress = (x: number) => {
    const rect = nav.current!.getBoundingClientRect();
    const cell = (rect.width - 16) / tabs.length;
    return Math.max(0, Math.min(tabs.length - 1, (x - rect.left - 8) / cell - .5));
  };
  return <div className={`dock-position ${app ? "dock-app" : ""}`}>
    <motion.nav ref={nav} className="glass-dock" aria-label={app ? "App sections" : "Quick navigation"}
      initial={reduce ? false : { y: 100, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ type: "spring", stiffness: 180, damping: 23, delay: .15 }}
      onPointerLeave={() => setHover(null)}
      onPointerDown={event => { if (event.button !== 0) return; suppressClick.current = false; gesture.current = { x: event.clientX, dragged: false }; }}
      onPointerMove={event => {
        if (!gesture.current) return;
        if (Math.abs(event.clientX - gesture.current.x) > 8) {
          gesture.current.dragged = true;
          event.currentTarget.setPointerCapture(event.pointerId);
          setDrag(progress(event.clientX));
        }
      }}
      onPointerUp={event => {
        if (gesture.current?.dragged) {
          suppressClick.current = true;
          router.push(tabs[Math.round(progress(event.clientX))].href);
          if (event.currentTarget.hasPointerCapture(event.pointerId)) event.currentTarget.releasePointerCapture(event.pointerId);
        }
        gesture.current = null; setDrag(null); setHover(null);
      }}
      onPointerCancel={() => { gesture.current = null; setDrag(null); setHover(null); }}
      onClickCapture={event => { if (suppressClick.current) { event.preventDefault(); event.stopPropagation(); suppressClick.current = false; } }}
      onKeyDown={event => {
        if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
        event.preventDefault(); const links = Array.from(event.currentTarget.querySelectorAll<HTMLAnchorElement>("a"));
        const current = links.indexOf(document.activeElement as HTMLAnchorElement);
        const next = event.key === "Home" ? 0 : event.key === "End" ? tabs.length - 1 : (current + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
        links[next]?.focus(); setHover(next);
      }}>
      <div className="dock-track">
        <motion.span className="dock-lens" aria-hidden="true" style={{ width: `${100 / tabs.length}%` }}
          animate={{ x: `${position * 100}%`, scale: drag !== null ? 1.06 : 1 }}
          transition={reduce || drag !== null ? { duration: 0 } : { type: "spring", stiffness: 380, damping: 30, mass: .7 }} />
        {tabs.map((tab, index) => <Link key={tab.href} href={tab.href} draggable={false} className="dock-item" aria-current={active === index ? "page" : undefined}
          onPointerEnter={event => { if (event.pointerType === "mouse") setHover(index); }} onFocus={() => setHover(index)} onBlur={() => setHover(null)}>
          <motion.span animate={{ y: !reduce && hover === index ? -3 : 0, scale: !reduce && hover === index ? 1.16 : 1 }} transition={{ type: "spring", stiffness: 350, damping: 22 }}><tab.icon size={21} strokeWidth={active === index ? 2.2 : 1.7} aria-hidden="true" /></motion.span>
          <span>{tab.label}</span>
        </Link>)}
      </div>
    </motion.nav>
  </div>;
}
