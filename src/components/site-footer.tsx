import Link from "next/link";
import { BrandMark } from "@/components/brand-mark";
import { brand, navigation } from "@/lib/brand";

export function SiteFooter() {
  return <footer className="site-footer">
    <div className="container-page">
      <div className="footer-top">
        <div><p className="footer-message">Good things happen<br />when we get together.</p><BrandMark /></div>
        <div><p className="max-w-sm text-sm leading-relaxed text-muted">Community halls. Open grounds. Space for the plans that bring people together.</p>
          <nav className="footer-links" aria-label="Footer">{[...navigation.footer.explore, ...navigation.footer.company].map((item) => <Link key={item.href} href={item.href}>{item.label}</Link>)}</nav>
          {brand.supportEmail ? <a href={`mailto:${brand.supportEmail}`} className="mt-5 inline-flex min-h-11 items-center text-sm text-primary underline underline-offset-4">{brand.supportEmail}</a> : null}
        </div>
      </div>
      <div className="footer-bottom"><p>© {new Date().getFullYear()} {brand.name}. All prices in Indian Rupees.</p><div>{navigation.footer.legal.map((item) => <Link key={item.href} href={item.href}>{item.label}</Link>)}</div></div>
    </div>
  </footer>;
}
