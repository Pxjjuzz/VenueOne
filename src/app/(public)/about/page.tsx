import type { Metadata } from "next";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { Pavilion } from "@/components/pavilion";
import { Reveal } from "@/components/motion/reveal";

export const metadata: Metadata = { title: "About", description: "VenueOne brings halls, grounds and the people who need them together." };

export default function AboutPage() {
  return <>
    <section className="editorial-hero container-page"><Reveal><p className="micro-label">About VenueOne</p><h1>Good things<br />start with<br /><span>a place.</span></h1><p>A family celebration. A neighbourhood match. A room full of people with something to share. We help you find the space for it.</p></Reveal><div className="editorial-model"><Pavilion /></div></section>
    <section className="editorial-band"><div className="container-page"><p className="micro-label">Built around getting together</p><h2>The place is only<br /><span>the beginning.</span></h2><p>VenueOne connects people looking for halls and grounds with the people who manage them. Explore the space, check the details and choose a time that fits.</p></div></section>
    <section className="container-page editorial-details">{[
      ["01", "Know the space", "Photos, capacities and facilities help you decide whether a venue works for your plans."],
      ["02", "See your options", "Compare hall sessions and hourly ground slots, with prices and approval requirements shown before you book."],
      ["03", "Keep it together", "Follow your booking status, payment details and cancellation terms from your account."],
    ].map(([number,title,body])=><Reveal key={number}><article><span className="micro-label">{number}</span><h2>{title}</h2><p>{body}</p></article></Reveal>)}</section>
    <section className="container-page editorial-end"><h2>What are you planning?</h2><Link href="/halls" className="solid-link">Explore halls <ArrowUpRight size={18} /></Link><Link href="/grounds" className="text-link">Find a ground <ArrowUpRight size={18} /></Link></section>
  </>;
}
