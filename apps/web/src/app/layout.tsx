import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Visual Pipeline | AI Starter',
  description: 'Production-ready AI Visual Pipeline starter architecture.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="bg-slate-50 min-h-screen text-slate-900 antialiased" suppressHydrationWarning>
        {children}
      </body>
    </html>
  )
}