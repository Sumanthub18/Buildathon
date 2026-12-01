
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Settings,
  LogOut,
  Package,
  MapPin,
  CheckCircle,
  ShieldCheck,
  Truck,
  ArrowRight,
} from 'lucide-react'

function TaskVerification() {
  const [pickupOtp, setPickupOtp] = useState('')
  const [deliveryOtp, setDeliveryOtp] = useState('')
  const [pickupVerified, setPickupVerified] = useState(false)
  const [deliveryVerified, setDeliveryVerified] = useState(false)
  const [message, setMessage] = useState('')

  // Demo OTP values. Backend verification will replace these later.
  const DEMO_PICKUP_OTP = '1234'
  const DEMO_DELIVERY_OTP = '5678'

  const verifyPickup = () => {
    if (pickupOtp === DEMO_PICKUP_OTP) {
      setPickupVerified(true)
      setMessage('Pickup successfully verified!')
    } else {
      setMessage('Incorrect pickup OTP. Please try again.')
    }
  }

  const verifyDelivery = () => {
    if (!pickupVerified) {
      setMessage('Please verify pickup before verifying delivery.')
      return
    }

    if (deliveryOtp === DEMO_DELIVERY_OTP) {
      setDeliveryVerified(true)
      setMessage('Delivery successfully verified!')
    } else {
      setMessage('Incorrect delivery OTP. Please try again.')
    }
  }

  return (
    <div className="min-h-screen bg-[#f7faf7] flex flex-col md:flex-row">

      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-[#123d2b] text-white md:min-h-screen p-6 flex flex-col">
        <h1 className="text-2xl font-bold mb-2">ShareBite</h1>
        <p className="text-green-200 text-sm mb-10">Volunteer Portal</p>

        <nav className="space-y-3">
          <Link to="/volunteer" className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/10">
            <LayoutDashboard size={20} />
            Dashboard
          </Link>

          <Link to="/volunteer/tasks" className="flex items-center gap-3 p-3 rounded-xl bg-white/15">
            <ClipboardList size={20} />
            My Tasks
          </Link>

          <Link to="/volunteer/history" className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/10">
            <History size={20} />
            Task History
          </Link>

          <Link to="/volunteer/settings" className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/10">
            <Settings size={20} />
            Settings
          </Link>
        </nav>

        <Link to="/" className="flex items-center gap-3 p-3 mt-10 rounded-xl hover:bg-white/10">
          <LogOut size={20} />
          Logout
        </Link>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-5 md:p-10">

        <div className="mb-8">
          <p className="text-gray-500 text-sm">Volunteer Portal / Task Verification</p>
          <h2 className="text-3xl font-bold text-gray-800 mt-1">
            Pickup & Delivery Verification
          </h2>
          <p className="text-gray-500 mt-2">
            Verify both stages to complete your delivery task.
          </p>
        </div>

        {/* Task Details */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-7">
          <div className="flex items-center gap-3">
            <div className="bg-green-100 p-3 rounded-xl">
              <Package className="text-green-700" size={24} />
            </div>
            <div>
              <h3 className="text-xl font-bold text-gray-800">Vegetable Rice</h3>
              <p className="text-sm text-gray-500">Helping Hands NGO · 20 meals</p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5 mt-6">
            <div className="flex gap-3">
              <MapPin className="text-green-700" />
              <div>
                <p className="text-xs text-gray-400">Pickup Location</p>
                <p className="font-medium text-gray-700">Rajajinagar</p>
              </div>
            </div>

            <div className="flex gap-3">
              <Truck className="text-green-700" />
              <div>
                <p className="text-xs text-gray-400">Delivery Location</p>
                <p className="font-medium text-gray-700">Malleshwaram</p>
              </div>
            </div>
          </div>
        </div>

        {/* Progress */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-7">
          <h3 className="font-bold text-gray-800 mb-5">Delivery Progress</h3>

          <div className="flex items-center gap-3">
            <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
              pickupVerified ? 'bg-green-600 text-white' : 'bg-gray-200 text-gray-500'
            }`}>
              {pickupVerified ? <CheckCircle /> : '1'}
            </div>

            <div className="flex-1">
              <p className="font-semibold text-gray-800">Food Pickup</p>
              <p className="text-xs text-gray-500">
                {pickupVerified ? 'Verified successfully' : 'Waiting for pickup verification'}
              </p>
            </div>

            <ArrowRight className="text-gray-400" />

            <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
              deliveryVerified ? 'bg-green-600 text-white' : 'bg-gray-200 text-gray-500'
            }`}>
              {deliveryVerified ? <CheckCircle /> : '2'}
            </div>

            <div className="flex-1">
              <p className="font-semibold text-gray-800">Food Delivery</p>
              <p className="text-xs text-gray-500">
                {deliveryVerified ? 'Verified successfully' : 'Waiting for delivery verification'}
              </p>
            </div>
          </div>
        </div>

        {/* OTP Verification Cards */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

          {/* Pickup OTP */}
          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <div className="flex items-center gap-3 mb-5">
              <div className="bg-green-100 p-3 rounded-xl">
                <Package className="text-green-700" />
              </div>
              <div>
                <h3 className="font-bold text-gray-800">Pickup Verification</h3>
                <p className="text-sm text-gray-500">Enter donor's pickup OTP</p>
              </div>
            </div>

            <label className="block text-sm text-gray-600 mb-2">Pickup OTP</label>
            <input
              type="text"
              maxLength="4"
              value={pickupOtp}
              onChange={(e) => setPickupOtp(e.target.value.replace(/\D/g, ''))}
              placeholder="Enter 4-digit OTP"
              disabled={pickupVerified}
              className="w-full border border-gray-200 rounded-xl p-4 outline-none focus:border-green-600 tracking-widest text-lg"
            />

            <button
              onClick={verifyPickup}
              disabled={pickupVerified || pickupOtp.length !== 4}
              className="w-full mt-4 bg-[#1c7549] text-white py-3 rounded-xl hover:bg-[#155c39] disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              {pickupVerified ? 'Pickup Verified' : 'Verify Pickup'}
            </button>
          </div>

          {/* Delivery OTP */}
          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <div className="flex items-center gap-3 mb-5">
              <div className="bg-blue-100 p-3 rounded-xl">
                <ShieldCheck className="text-blue-700" />
              </div>
              <div>
                <h3 className="font-bold text-gray-800">Delivery Verification</h3>
                <p className="text-sm text-gray-500">Enter NGO's delivery OTP</p>
              </div>
            </div>

            <label className="block text-sm text-gray-600 mb-2">Delivery OTP</label>
            <input
              type="text"
              maxLength="4"
              value={deliveryOtp}
              onChange={(e) => setDeliveryOtp(e.target.value.replace(/\D/g, ''))}
              placeholder="Enter 4-digit OTP"
              disabled={!pickupVerified || deliveryVerified}
              className="w-full border border-gray-200 rounded-xl p-4 outline-none focus:border-green-600 tracking-widest text-lg disabled:bg-gray-100"
            />

            <button
              onClick={verifyDelivery}
              disabled={!pickupVerified || deliveryVerified || deliveryOtp.length !== 4}
              className="w-full mt-4 bg-blue-600 text-white py-3 rounded-xl hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              {deliveryVerified ? 'Delivery Verified' : 'Verify Delivery'}
            </button>
          </div>

        </div>

        {/* Message */}
        {message && (
          <div className={`mt-6 p-4 rounded-xl text-sm font-medium ${
            message.includes('successfully')
              ? 'bg-green-100 text-green-800'
              : 'bg-red-100 text-red-700'
          }`}>
            {message}
          </div>
        )}

        {/* Completion */}
        {deliveryVerified && (
          <div className="mt-6 bg-green-100 border border-green-200 rounded-2xl p-6 text-center">
            <CheckCircle size={45} className="text-green-700 mx-auto mb-3" />
            <h3 className="text-xl font-bold text-green-800">Delivery Completed!</h3>
            <p className="text-green-700 mt-2">
              Both pickup and delivery have been verified successfully.
            </p>
          </div>
        )}

        <p className="text-xs text-gray-400 mt-6">
          Demo only: Pickup OTP is 1234 and delivery OTP is 5678.
          Real OTP verification will be handled by the backend.
        </p>

      </main>
    </div>
  )
}

export default TaskVerification
