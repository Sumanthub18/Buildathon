
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Settings,
  LogOut,
  MapPin,
  Navigation,
  Truck,
  Package,
  Clock,
  LocateFixed,
  CheckCircle,
  Route,
} from 'lucide-react'

function DeliveryTracking() {
  const [location, setLocation] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [deliveryStatus, setDeliveryStatus] = useState('On the way to pickup')

  const getCurrentLocation = () => {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by this browser.')
      return
    }

    setLoading(true)
    setError('')

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        })
        setLoading(false)
      },
      () => {
        setError('Unable to access your location. Please allow location permission.')
        setLoading(false)
      },
      { enableHighAccuracy: true, timeout: 10000 }
    )
  }

  const stages = [
    'On the way to pickup',
    'Food picked up',
    'On the way to NGO',
    'Delivered successfully',
  ]

  const currentStage = stages.indexOf(deliveryStatus)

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
          <p className="text-gray-500 text-sm">Volunteer Portal / Delivery Tracking</p>
          <h2 className="text-3xl font-bold text-gray-800 mt-1">Delivery Tracking</h2>
          <p className="text-gray-500 mt-2">
            Track your food pickup and delivery journey.
          </p>
        </div>

        {/* Task Information */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-7">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div>
              <span className="text-xs font-semibold bg-green-100 text-green-700 px-3 py-1 rounded-full">
                Active Delivery
              </span>
              <h3 className="text-xl font-bold text-gray-800 mt-3">Vegetable Rice</h3>
              <p className="text-gray-500 text-sm mt-1">Helping Hands NGO · 20 meals</p>
            </div>

            <div className="bg-green-50 p-4 rounded-xl">
              <p className="text-xs text-gray-500">Current Status</p>
              <p className="font-bold text-green-700 mt-1">{deliveryStatus}</p>
            </div>
          </div>
        </div>

        {/* Locations */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-7">
          <div className="bg-white p-6 rounded-2xl shadow-sm">
            <div className="flex gap-3">
              <div className="bg-green-100 p-3 rounded-xl">
                <Package className="text-green-700" />
              </div>
              <div>
                <p className="text-sm text-gray-400">Pickup Location</p>
                <h3 className="font-bold text-gray-800 mt-1">Rajajinagar</h3>
                <p className="text-xs text-gray-500 mt-1">Food Donor</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-sm">
            <div className="flex gap-3">
              <div className="bg-blue-100 p-3 rounded-xl">
                <MapPin className="text-blue-700" />
              </div>
              <div>
                <p className="text-sm text-gray-400">Delivery Location</p>
                <h3 className="font-bold text-gray-800 mt-1">Malleshwaram</h3>
                <p className="text-xs text-gray-500 mt-1">Helping Hands NGO</p>
              </div>
            </div>
          </div>
        </div>

        {/* Map Area */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-7">
          <div className="flex items-center gap-3 mb-5">
            <Route className="text-green-700" />
            <h3 className="text-xl font-bold text-gray-800">Live Location</h3>
          </div>

          <div className="bg-[#e9f2e9] rounded-2xl min-h-64 flex flex-col items-center justify-center text-center p-6">
            <div className="bg-white rounded-full p-4 shadow-sm mb-4">
              <MapPin size={35} className="text-green-700" />
            </div>
            <h4 className="font-bold text-gray-800">Your Location</h4>

            {location ? (
              <p className="text-sm text-gray-600 mt-2">
                Latitude: {location.latitude.toFixed(6)}
                <br />
                Longitude: {location.longitude.toFixed(6)}
              </p>
            ) : (
              <p className="text-sm text-gray-500 mt-2">
                Allow GPS access to view your current coordinates.
              </p>
            )}

            <button
              onClick={getCurrentLocation}
              disabled={loading}
              className="mt-5 flex items-center gap-2 bg-[#1c7549] text-white px-5 py-3 rounded-xl hover:bg-[#155c39] disabled:bg-gray-400"
            >
              <LocateFixed size={18} />
              {loading ? 'Getting Location...' : 'Get My Location'}
            </button>

            {error && (
              <p className="text-sm text-red-600 mt-3">{error}</p>
            )}
          </div>

          <p className="text-xs text-gray-400 mt-3">
            This demo displays your GPS coordinates only. A live map and route will be connected later.
          </p>
        </div>

        {/* Delivery Progress */}
        <div className="bg-white rounded-2xl p-6 shadow-sm">
          <h3 className="text-xl font-bold text-gray-800 mb-6">Delivery Progress</h3>

          <div className="space-y-5">
            {stages.map((stage, index) => (
              <div key={stage} className="flex items-center gap-4">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                  index <= currentStage
                    ? 'bg-green-600 text-white'
                    : 'bg-gray-100 text-gray-400'
                }`}>
                  {index <= currentStage ? <CheckCircle size={20} /> : index + 1}
                </div>

                <div className="flex-1">
                  <p className={`font-medium ${
                    index <= currentStage ? 'text-green-700' : 'text-gray-400'
                  }`}>
                    {stage}
                  </p>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-7 border-t pt-6">
            <p className="text-sm text-gray-500 mb-3">Demo: Update delivery status</p>

            <div className="flex flex-wrap gap-3">
              {stages.map((stage) => (
                <button
                  key={stage}
                  onClick={() => setDeliveryStatus(stage)}
                  className={`px-4 py-2 rounded-xl text-sm ${
                    deliveryStatus === stage
                      ? 'bg-[#1c7549] text-white'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  {stage}
                </button>
              ))}
            </div>
          </div>
        </div>

      </main>
    </div>
  )
}

export default DeliveryTracking
