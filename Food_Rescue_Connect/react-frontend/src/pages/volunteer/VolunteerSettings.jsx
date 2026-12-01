
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Gift,
  QrCode,
  Settings,
  User,
  Phone,
  Mail,
  MapPin,
  Clock,
  Save,
  ArrowLeft,
} from 'lucide-react'

function VolunteerSettings() {
  const [name, setName] = useState('Volunteer Name')
  const [email, setEmail] = useState('volunteer@example.com')
  const [phone, setPhone] = useState('')
  const [location, setLocation] = useState('')
  const [availability, setAvailability] = useState('Available')
  const [saved, setSaved] = useState(false)

  const navItems = [
    { label: 'Dashboard', path: '/volunteer', icon: LayoutDashboard },
    { label: 'My Tasks', path: '/volunteer/tasks', icon: ClipboardList },
    { label: 'Task History', path: '/volunteer/history', icon: History },
    { label: 'QR Verification', path: '/volunteer/qr-verification', icon: QrCode },
    { label: 'Rewards', path: '/volunteer/rewards', icon: Gift },
    { label: 'Settings', path: '/volunteer/settings', icon: Settings },
  ]

  const handleSave = (e) => {
    e.preventDefault()
    setSaved(true)
  }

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
                  item.path === '/volunteer/settings'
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
          to="/volunteer"
          className="mb-6 inline-flex items-center gap-2 text-sm text-gray-600 hover:text-green-700"
        >
          <ArrowLeft size={17} /> Back to Dashboard
        </Link>

        <h2 className="text-3xl font-bold text-gray-800">
          Volunteer Profile & Settings
        </h2>
        <p className="mt-2 text-gray-500">
          Manage your personal details and delivery availability.
        </p>

        <form onSubmit={handleSave} className="mt-8 max-w-3xl space-y-6">
          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <div className="mb-6 flex items-center gap-3">
              <div className="rounded-xl bg-green-100 p-3">
                <User className="text-green-700" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-800">Personal Information</h3>
                <p className="text-sm text-gray-500">Your account details</p>
              </div>
            </div>

            <div className="space-y-5">
              <div>
                <label className="mb-2 block text-sm font-medium text-gray-700">
                  Full Name
                </label>
                <input
                  value={name}
                  onChange={(e) => {
                    setName(e.target.value)
                    setSaved(false)
                  }}
                  className="w-full rounded-xl border border-gray-200 px-4 py-3 outline-none focus:border-green-600"
                  required
                />
              </div>

              <div>
                <label className="mb-2 flex items-center gap-2 text-sm font-medium text-gray-700">
                  <Mail size={16} /> Email Address
                </label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => {
                    setEmail(e.target.value)
                    setSaved(false)
                  }}
                  className="w-full rounded-xl border border-gray-200 px-4 py-3 outline-none focus:border-green-600"
                  required
                />
              </div>

              <div>
                <label className="mb-2 flex items-center gap-2 text-sm font-medium text-gray-700">
                  <Phone size={16} /> Phone Number
                </label>
                <input
                  type="tel"
                  value={phone}
                  onChange={(e) => {
                    setPhone(e.target.value)
                    setSaved(false)
                  }}
                  placeholder="Enter your phone number"
                  className="w-full rounded-xl border border-gray-200 px-4 py-3 outline-none focus:border-green-600"
                  required
                />
              </div>
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <div className="mb-6 flex items-center gap-3">
              <div className="rounded-xl bg-green-100 p-3">
                <MapPin className="text-green-700" />
              </div>
              <div>
                <h3 className="font-semibold text-gray-800">Location & Availability</h3>
                <p className="text-sm text-gray-500">Help us find suitable delivery tasks</p>
              </div>
            </div>

            <div className="space-y-5">
              <div>
                <label className="mb-2 block text-sm font-medium text-gray-700">
                  Preferred Location
                </label>
                <input
                  value={location}
                  onChange={(e) => {
                    setLocation(e.target.value)
                    setSaved(false)
                  }}
                  placeholder="Enter your area or city"
                  className="w-full rounded-xl border border-gray-200 px-4 py-3 outline-none focus:border-green-600"
                  required
                />
              </div>

              <div>
                <label className="mb-2 flex items-center gap-2 text-sm font-medium text-gray-700">
                  <Clock size={16} /> Volunteer Availability
                </label>
                <select
                  value={availability}
                  onChange={(e) => {
                    setAvailability(e.target.value)
                    setSaved(false)
                  }}
                  className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 outline-none focus:border-green-600"
                >
                  <option>Available</option>
                  <option>Busy</option>
                  <option>Unavailable</option>
                </select>
              </div>
            </div>
          </div>

          <button
            type="submit"
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#216b4b] py-3 font-semibold text-white hover:bg-[#174d38] sm:w-auto sm:px-8"
          >
            <Save size={18} /> Save Changes
          </button>

          {saved && (
            <p className="rounded-xl bg-green-50 p-4 text-sm font-medium text-green-700">
              Your settings have been saved in this demo session.
            </p>
          )}
        </form>

        <p className="mt-6 text-xs text-gray-400">
          Demo only: Profile changes are stored in local page state. Account
          updates and permanent storage will be connected to the backend later.
        </p>
      </main>
    </div>
  )
}

export default VolunteerSettings
