"use client";
import { useRef, useState, type CSSProperties } from "react";
import { motion, useReducedMotion, useScroll, useSpring, useTransform } from "framer-motion";
import { Layers3, RotateCcw } from "lucide-react";

function Block({ x = 0, y = 0, z = 0, w = 280, d = 200, h = 12, tone = "" }) {
  return <div className={`pavilion-block ${tone}`} style={{ "--w": `${w}px`, "--d": `${d}px`, "--h": `${h}px`, transform: `translate3d(${x}px,${y}px,${z}px)` } as CSSProperties}>{["top", "bottom", "front", "back", "left", "right"].map(face => <i key={face} className={`face-${face}`} />)}</div>;
}

export function Pavilion({ compact = false }: { compact?: boolean }) {
  const root = useRef<HTMLDivElement>(null);
  const scene = useRef<HTMLDivElement>(null);
  const reduce = useReducedMotion();
  const [open, setOpen] = useState(false);
  const { scrollYProgress } = useScroll({ target: root, offset: ["start end", "end start"] });
  const roof = useTransform(scrollYProgress, [0, .5, 1], [90, 165, 110]);
  const turn = useTransform(scrollYProgress, [0, 1], [-42, -20]);
  const roofTarget = useTransform(() => open ? 195 : reduce ? 135 : roof.get());
  const roofPosition = useSpring(roofTarget, { stiffness: 90, damping: 20 });
  return <div ref={root} className={`pavilion ${compact ? "pavilion-compact" : ""}`} onPointerMove={event => {
    if (reduce || event.pointerType === "touch") return;
    const rect = event.currentTarget.getBoundingClientRect();
    scene.current?.style.setProperty("--pointer-turn", `${((event.clientX - rect.left) / rect.width - .5) * 24}deg`);
    scene.current?.style.setProperty("--pointer-tilt", `${((event.clientY - rect.top) / rect.height - .5) * -14}deg`);
  }} onPointerLeave={() => { scene.current?.style.setProperty("--pointer-turn", "0deg"); scene.current?.style.setProperty("--pointer-tilt", "0deg"); }}>
    <div className="pavilion-perspective" role="img" aria-label="Interactive three-dimensional pavilion with a roof that lifts as you scroll">
      <motion.div className="pavilion-rotation" style={reduce ? { rotateZ: -32 } : { rotateZ: turn }}><div ref={scene} className="pavilion-world">
        <Block x={-30} y={-30} w={340} d={260} h={12} tone="pavilion-lawn" />
        <Block z={12} h={12} />
        {[12, 128, 254].flatMap(x => [12, 174].map(y => <Block key={`${x}-${y}`} x={x} y={y} z={24} w={14} d={14} h={90} tone="pavilion-column" />))}
        <Block x={12} y={12} z={24} w={14} d={176} h={86} tone="pavilion-glass" />
        <Block x={12} y={12} z={24} w={256} d={8} h={86} tone="pavilion-glass" />
        {[0, 1, 2].map(i => <Block key={i} x={80 - i * 12} y={200 + i * 16} z={0} w={120 + i * 24} d={16} h={24 - i * 6} />)}
        {[60, 140, 220].map(x => <Block key={x} x={x} y={80} z={24} w={28} d={28} h={20} tone="pavilion-table" />)}
        <motion.div className="pavilion-roof" style={{ z: reduce ? (open ? 195 : 135) : roofPosition }}>
          <Block h={12} tone="pavilion-roof-slab" />
          {Array.from({ length: 8 }, (_, i) => <Block key={i} x={i * 39} z={12} w={5} d={200} h={5} tone="pavilion-column" />)}
        </motion.div>
      </div></motion.div>
    </div>
    {!compact && <button type="button" className="pavilion-control liquid-panel" aria-pressed={open} onClick={() => setOpen(value => !value)}>{open ? <RotateCcw size={17} aria-hidden="true" /> : <Layers3 size={17} aria-hidden="true" />}{open ? "Reset the view" : "Lift the roof"}</button>}
  </div>;
}
