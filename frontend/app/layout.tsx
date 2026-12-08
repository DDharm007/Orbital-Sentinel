import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Orbital Sentinel | Telemetry Research", description: "Research console for historical NASA SMAP and MSL benchmark telemetry" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
