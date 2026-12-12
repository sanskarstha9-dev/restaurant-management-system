import { QRCodeSVG } from 'qrcode.react'
import { useApi } from '../api/useApi.js'

// The QR code to print and put on the tables. It opens the public menu.
export default function MenuQrPage() {
  const { data: profile } = useApi('/public/profile/')

  // The address this page was opened with, e.g. http://192.168.1.10:5173
  const menuUrl = `${window.location.origin}/menu`
  const onlyWorksHere = ['localhost', '127.0.0.1'].includes(window.location.hostname)

  return (
    <main className="mx-auto max-w-md p-6 text-center">
      {onlyWorksHere && (
        <p role="alert" className="mb-6 rounded-lg bg-amber-100 p-4 text-left text-amber-950 print:hidden">
          This code only works on this laptop. To make one that works on phones, open this page with the
          laptop&apos;s Wi-Fi address instead of &quot;{window.location.hostname}&quot;.
        </p>
      )}

      <h1 className="text-2xl font-bold">{profile?.name}</h1>
      <p className="mt-1 text-lg">Scan to see our menu</p>
      <QRCodeSVG value={menuUrl} size={256} marginSize={4} title="QR code for the menu" className="mx-auto mt-4" />
      <p className="mt-2 text-sm break-all text-stone-600">{menuUrl}</p>

      <button
        onClick={() => window.print()}
        className="mt-6 min-h-11 rounded-lg bg-orange-700 px-6 font-medium text-white hover:bg-orange-800 print:hidden"
      >
        Print
      </button>
    </main>
  )
}
