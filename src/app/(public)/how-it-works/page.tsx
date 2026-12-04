import type { Metadata } from "next";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { Reveal } from "@/components/motion/reveal";

export const metadata: Metadata = { title: "How it works", description: "Find a venue, choose your time and follow your booking with VenueOne." };
const steps = [
  ["01", "Find your place.", "Browse halls and grounds by location, capacity, facilities or sport. Open a listing to see its photos, prices and booking requirements."],
  ["02", "Make time for it.", "Choose a morning, afternoon or full-day hall session, or book a ground by the hour. Check the calendar for available dates and times."],
  ["03", "Book or request.", "Some venues offer instant confirmation; others require owner approval. The booking page shows which applies. For approved requests, a payment window begins."],
  ["04", "Complete your payment.", "Review the total and cancellation terms before paying. Follow the payment status on your booking page."],
  ["05", "You’re all set.", "Your account keeps your booking reference, status history and payment record together. Return there to check details or request an eligible cancellation."],
];
export default function HowItWorksPage() {
  return <>
    <section className="editorial-hero editorial-hero-simple container-page"><Reveal><p className="micro-label">How it works</p><h1>From “where?”<br />to <span>“see you there.”</span></h1><p>Your next get-together, one step at a time.</p><Link href="/halls" className="solid-link">Find a venue <ArrowUpRight size={18} /></Link></Reveal></section>
    <section className="container-page booking-journey" aria-label="Booking steps">{steps.map(([number,title,body])=><Reveal key={number}><article><span>{number}</span><div><h2>{title}</h2><p>{body}</p></div><ArrowUpRight aria-hidden="true" /></article></Reveal>)}</section>
    <section className="editorial-band"><div className="container-page"><p className="micro-label">For venue owners</p><h2>Your space.<br /><span>Their next occasion.</span></h2><p>Apply for owner access, then create your listing with photos, pricing and operating hours. Each venue is reviewed separately before publication. Once published, manage requests, bookings and blocked dates from your workspace.</p><Link href="/list-your-venue" className="glass-link">List your venue <ArrowUpRight size={18} /></Link></div></section>
    <section className="container-page editorial-details"><Reveal><article><span className="micro-label">Before you book</span><h2>Check the terms.</h2><p>The cancellation policy shown at checkout is saved with your booking. Review it before paying.</p><Link href="/refund-policy" className="text-link">Cancellation policy <ArrowUpRight size={16} /></Link></article></Reveal><Reveal><article><span className="micro-label">If plans change</span><h2>Follow your refund.</h2><p>Cancellation and refund processing are separate steps. Check your booking record for updates; settlement times depend on the payment provider and bank.</p></article></Reveal><Reveal><article><span className="micro-label">Need a hand?</span><h2>Talk to the team.</h2><p>Include your booking reference so the team can find the details of your request.</p><Link href="/contact" className="text-link">Get in touch <ArrowUpRight size={16} /></Link></article></Reveal></section>
  </>;
}
