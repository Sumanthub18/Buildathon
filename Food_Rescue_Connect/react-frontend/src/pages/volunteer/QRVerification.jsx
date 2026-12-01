
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { QRCodeSVG } from 'qrcode.react'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Gift,
  QrCode,
  CheckCircle,
  Package,
  Truck,
  ArrowLeft,
} from 'lucide-react'

function QRVerification() {
  const [verificationType, setVerificationType] = useState('pickup')
  const [pickupVerified, setPickupVerified] = useState(false)
  const [deliveryVerified, setDeliveryVerified] = useState(false)
  const [message, setMessage] = useState('')

  const pickupQR = 'SHAREBITE-PICKUP-TASK-001'
  const deliveryQR = 'SHAREBITE-DELIVERY-TASK-001'

  const currentQR =
    verificationType === 'pickup' ? pickupQR : deliveryQR

  const handleVerification = () => {
    if (verificationType === 'pickup') {
      setPickupVerified(true)
      setMessage('Pickup QR verified successfully!')
    } else if (!pickupVerified) {
      setMessage('Please verify pickup before delivery.')
    } else {
      setDeliveryVerified(true)
      setMessage('Delivery QR verified successfully!')
    }
  }

  const navItems = [
    { label: 'Dashboard', path: '/volunteer', icon: LayoutDashboard },
    { label: 'My Tasks', path: '/volunteer/tasks', icon: ClipboardList },
    { label: 'Task History', path: '/volunteer/history', icon: History },
    { label: 'QR Verification', path: '/volunteer/qr-verification', icon: QrCode },
    { label: 'Rewards', path: '/volunteer/rewards', icon: Gift },
  ]

  return (
    <div className="min-h-screen bg-[#f7faf7] md:flex">
      <aside className="w-full bg-[#174d38] p-6 text-white md:min-h-screen md:w-64">
        <h1 className="mb-2 text-2xl font-bold">ShareBite</h1>
        <p className="mb-8 text-sm text-green-100">Volunteer Portal</p>

        <nav className="space-y-2">
          {navItems.map((item) => {
            const Icon = item.icon
            return (
              <Link
                key={item.label}
                to={item.path}
                className={`flex items-center gap-3 rounded-xl px-4 py-3 ${
                  item.path === '/volunteer/qr-verification'
                    ? 'bg-white text-[#174d38]'
                    : 'text-green-100 hover:bg-white/10'
                }`}
              >
                <Icon size={19} />
                {item.label}
              </Link>
            )
          })}
        </nav>
      </aside>

      <main className="flex-1 p-5 md:p-10">
        <Link
          to="/volunteer/tasks"
          className="mb-6 inline-flex items-center gap-2 text-sm text-gray-600 hover:text-green-700"
        >
          <ArrowLeft size={17} /> Back to My Tasks
        </Link>

        <h2 className="text-3xl font-bold text-gray-800">
          QR Code Verification
        </h2>
        <p className="mt-2 text-gray-500">
          Verify food pickup and delivery using QR codes.
        </p>

        <div className="mt-8 grid gap-6 lg:grid-cols-2">
          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h3 className="mb-4 text-lg font-semibold text-gray-800">
              Select Verification
            </h3>

            <div className="grid grid-cols-2 gap-3">
              <button
                onClick={() => {
                  setVerificationType('pickup')
                  setMessage('')
                }}
                className={`rounded-xl border p-4 text-left ${
                  verificationType === 'pickup'
                    ? 'border-green-600 bg-green-50'
                    : 'border-gray-200'
                }`}
              >
                <Package className="mb-2 text-green-700" />
                <p className="font-semibold">Food Pickup</p>
                <p className="mt-1 text-xs text-gray-500">
                  Verify collection
                </p>
              </button>

              <button
                onClick={() => {
                  setVerificationType('delivery')
                  setMessage('')
                }}
                className={`rounded-xl border p-4 text-left ${
                  verificationType === 'delivery'
                    ? 'border-green-600 bg-green-50'
                    : 'border-gray-200'
                }`}
              >
                <Truck className="mb-2 text-green-700" />
                <p className="font-semibold">Food Delivery</p>
                <p className="mt-1 text-xs text-gray-500">
                  Verify handover
                </p>
              </button>
            </div>

            <div className="mt-8 rounded-xl bg-gray-50 p-5 text-center">
              <p className="mb-4 font-semibold text-gray-700">
                {verificationType === 'pickup'
                  ? 'Pickup QR Code'
                  : 'Delivery QR Code'}
              </p>

              <div className="inline-block rounded-xl bg-white p-4 shadow-sm">
                <QRCodeSVG value={currentQR} size={190} />
              </div>

              <p className="mt-4 break-all text-xs text-gray-400">
                {currentQR}
              </p>
            </div>

            <button
              onClick={handleVerification}
              disabled={
                (verificationType === 'pickup' && pickupVerified) ||
                (verificationType === 'delivery' &&
                  (deliveryVerified || !pickupVerified))
              }
              className="mt-6 w-full rounded-xl bg-[#216b4b] py-3 font-semibold text-white hover:bg-[#174d38] disabled:cursor-not-allowed disabled:bg-gray-300"
            >
              {verificationType === 'pickup'
                ? pickupVerified
                  ? 'Pickup Verified'
                  : 'Confirm Pickup Verification'
                : deliveryVerified
                  ? 'Delivery Verified'
                  : 'Confirm Delivery Verification'}
            </button>

            {message && (
              <p className="mt-4 text-center text-sm font-medium text-green-700">
                {message}
              </p>
            )}
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h3 className="mb-6 text-lg font-semibold text-gray-800">
              Verification Progress
            </h3>

            <div className="space-y-6">
              <div className="flex items-center gap-4 rounded-xl border p-4">
                <div className="rounded-full bg-green-100 p-3">
                  <Package className="text-green-700" />
                </div>
                <div className="flex-1">
                  <p className="font-semibold text-gray-800">Food Pickup</p>
                  <p className="text-sm text-gray-500">
                    Verify when collecting food from donor.
                  </p>
                </div>
                {pickupVerified && (
                  <CheckCircle className="text-green-600" />
                )}
              </div>

              <div className="flex items-center gap-4 rounded-xl border p-4">
                <div className="rounded-full bg-blue-100 p-3">
                  <Truck className="text-blue-700" />
                </div>
                <div className="flex-1">
                  <p className="font-semibold text-gray-800">Food Delivery</p>
                  <p className="text-sm text-gray-500">
                    Verify when handing food to the NGO.
                  </p>
                </div>
                {deliveryVerified && (
                  <CheckCircle className="text-green-600" />
                )}
              </div>
            </div>

            {deliveryVerified && (
              <div className="mt-6 rounded-xl bg-green-50 p-5 text-center">
                <CheckCircle
                  size={38}
                  className="mx-auto mb-2 text-green-600"
                />
                <h4 className="font-bold text-green-800">
                  Delivery Completed!
                </h4>
                <p className="mt-1 text-sm text-green-700">
                  Both verification steps are complete.
                </p>
              </div>
            )}
          </div>
        </div>

        <p className="mt-6 text-xs text-gray-400">
          Demo only: These QR codes and verification steps use local frontend
          state. Actual QR scanning and secure verification will be connected
          to the backend later.
        </p>
      </main>
    </div>
  )
}

export default QRVerification
