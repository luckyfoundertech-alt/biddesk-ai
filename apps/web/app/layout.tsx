import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: "BidDesk AI | Tender Intelligence",
  description: "Discover, understand and prepare government tenders with confidence."
};
export default function RootLayout({children}:{children:React.ReactNode}) {
  return <html lang="en"><body>{children}</body></html>;
}
