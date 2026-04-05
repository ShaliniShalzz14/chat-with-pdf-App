import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Chat with PDF',
  description: 'AI-powered document Q&A system',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
