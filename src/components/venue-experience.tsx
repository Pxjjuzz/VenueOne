"use client";

import Image, { getImageProps } from "next/image";
import Link from "next/link";
import { useRef } from "react";
import { motion, useReducedMotion, useScroll, useTransform } from "framer-motion";
import { ArrowDown, ArrowUpRight, Building2, Clock3, Trees } from "lucide-react";
import { Pavilion } from "@/components/pavilion";
import { Reveal } from "@/components/motion/reveal";

function ConceptArtwork({ eager = false }: { eager?: boolean }) {
  const { props: desktop } = getImageProps({ src: "/images/venueone-pavilion.webp", alt: "", width: 1774, height: 887, sizes: "(max-aspect-ratio: 2/1) 220vh, 100vw" });
  const { props: mobile } = getImageProps({ src: "/images/venueone-pavilion-mobile.webp", alt: "", width: 941, height: 1672, sizes: "100vw" });
  return <picture className="concept-artwork"><source media="(max-width: 760px)" srcSet={mobile.srcSet} sizes={mobile.sizes} />
    <img {...desktop} alt="" loading={eager ? "eager" : "lazy"} fetchPriority={eager ? "high" : "auto"} />
  </picture>;
}

function ExpandingVenue() {
  const track = useRef<HTMLElement>(null);
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: track, offset: ["start start", "end end"] });
  const clip = useTransform(scrollYProgress, [0, .7], ["inset(12% 13% 12% 13% round 64px)", "inset(0% 0% 0% 0% round 0px)"]);
  const scale = useTransform(scrollYProgress, [0, 1], [1.25, 1]);
  const y = useTransform(scrollYProgress, [0, .8], [70, 0]);
  return <section ref={track} className="expand-story" aria-labelledby="story-title">
    <div className="expand-sticky">
      <motion.div className="expand-frame" style={reduce ? undefined : { clipPath: clip }}>
        <motion.div className="expand-media" style={reduce ? undefined : { scale }}><ConceptArtwork /></motion.div>
        <div className="expand-scrim" />
        <motion.div className="expand-copy" style={reduce ? undefined : { y }}>
          <p className="micro-label">Less planning. More being there.</p>
          <h2 id="story-title">Make it<br /><span>a moment.</span></h2>
          <p>The right space brings it all together.<br />Find yours, then make it your own.</p>
          <Link href="/halls" className="glass-link">Explore the halls<ArrowUpRight size={18} aria-hidden="true" /></Link>
        </motion.div>
        <p className="expand-credit">An original VenueOne concept</p>
      </motion.div>
    </div>
  </section>;
}

export function VenueExperience() {
  const hero = useRef<HTMLElement>(null);
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: hero, offset: ["start start", "end start"] });
  const imageY = useTransform(scrollYProgress, [0, 1], [0, 180]);
  const textY = useTransform(scrollYProgress, [0, 1], [0, -90]);
  const opacity = useTransform(scrollYProgress, [0, .7], [1, .15]);
  return <div className="experience-home">
    <section ref={hero} className="immersive-hero" aria-labelledby="hero-title">
      <motion.div className="hero-photograph" style={reduce ? undefined : { y: imageY }}>
        <ConceptArtwork eager />
      </motion.div>
      <div className="hero-scrim" />
      <motion.div className="hero-main" style={reduce ? undefined : { y: textY, opacity }}>
        <motion.p className="micro-label" initial={reduce ? false : { opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: .1, duration: .7 }}>Halls. Grounds. Good times.</motion.p>
        <h1 id="hero-title">{["Every plan.", "One place."].map((line, index) => <span className="hero-line" key={line}><motion.span initial={reduce ? false : { y: "110%", rotate: 4, filter: "blur(12px)" }} animate={{ y: 0, rotate: 0, filter: "blur(0px)" }} transition={{ duration: 1, delay: .18 + index * .16, ease: [.16, 1, .3, 1] }}>{line}</motion.span></span>)}</h1>
        <motion.p className="hero-description" initial={reduce ? false : { opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .7, delay: .65 }}>From your next big celebration to your next great game. <br />Find a space worth getting together for.</motion.p>
      </motion.div>
      <div className="hero-explore"><a href="#choose-space" className="glass-link">Discover the spaces <ArrowDown size={18} aria-hidden="true" /></a><p>An original VenueOne concept</p></div>
    </section>

    <section id="choose-space" className="choose-section container-page">
      <Reveal><div className="section-intro"><p className="micro-label">Your occasion. Your kind of space.</p><h2>What’s the <span>plan?</span></h2><p>Pick a space. Bring your people.<br />We’ll help with the place.</p></div></Reveal>
      <div className="occasion-grid">
        <Reveal className="occasion-wrap"><Link href="/halls" className="occasion-card occasion-hall">
          <div className="occasion-visual"><Image src="/images/venueone-pavilion.webp" alt="" fill sizes="(max-width: 700px) 100vw, 50vw" className="object-cover" /></div>
          <div className="occasion-overlay" /><span className="occasion-tag liquid-panel"><Building2 size={16} aria-hidden="true" />Gather indoors</span>
          <div className="occasion-copy"><span>For the moments that matter</span><h3>Bring everyone<br />together.</h3><div><p>Community halls · Half or full day</p><span className="round-link"><ArrowUpRight size={24} aria-hidden="true" /></span></div></div>
        </Link></Reveal>
        <Reveal delay={.12} className="occasion-wrap"><Link href="/grounds" className="occasion-card occasion-ground">
          <div className="field-art" aria-hidden="true"><div className="field-plane"><i /><b /><span /><em /></div><div className="field-ball" /></div>
          <span className="occasion-tag liquid-panel"><Trees size={16} aria-hidden="true" />Head outdoors</span>
          <div className="occasion-copy"><span>A little fresh air. A lot of possibility.</span><h3>Make room<br />to play.</h3><div><p>Grounds & turfs · Book by the hour</p><span className="round-link"><ArrowUpRight size={24} aria-hidden="true" /></span></div></div>
        </Link></Reveal>
      </div>
    </section>

    <section className="spatial-section container-page" aria-labelledby="spatial-title">
      <div className="spatial-model"><Pavilion /><p className="model-label">Concept pavilion / Move your cursor to look around</p></div>
      <div className="spatial-copy"><Reveal><p className="micro-label">See the bigger picture</p><h2 id="spatial-title">A space.<br />So many<br /><span>possibilities.</span></h2><p>Room for the guest list. Space for the game. Find the facilities, capacity and available times that work for your plans.</p><Link href="/halls" className="solid-link">Find your venue <ArrowUpRight size={18} aria-hidden="true" /></Link></Reveal></div>
    </section>

    <ExpandingVenue />

    <section className="planning-section container-page"><Reveal><div className="section-intro"><p className="micro-label">All the details. None of the guesswork.</p><h2>More yes.<br /><span>Less back-and-forth.</span></h2></div></Reveal>
      <div className="planning-list">{[
        ["01", "A place that fits", "Compare capacities, facilities and venue photos before you decide."],
        ["02", "A time that works", "See available half-day, full-day or hourly slots for your occasion."],
        ["03", "The details, upfront", "Check prices, approval requirements and cancellation terms before you book."],
      ].map(([number, title, description], index) => <Reveal key={number} delay={index * .08}><article><span>{number}</span><h3>{title}</h3><p>{description}</p><Clock3 size={22} aria-hidden="true" /></article></Reveal>)}</div><Link href="/how-it-works" className="text-link">See how booking works <ArrowUpRight size={17} aria-hidden="true" /></Link>
    </section>
    <section className="host-section"><div className="container-page"><Reveal><p className="micro-label">Your space belongs here.</p><h2>Open the doors.<br /><span>Let the plans begin.</span></h2><p>List your hall or ground. Set your availability.<br />Welcome your next booking.</p><Link href="/list-your-venue" className="glass-link">Become a venue partner <ArrowUpRight size={18} aria-hidden="true" /></Link></Reveal><div className="host-monogram" aria-hidden="true">v1</div></div></section>
  </div>;
}
