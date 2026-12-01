
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  Users,
  Utensils,
  ShieldCheck,
  Truck,
  BarChart3,
  Bell,
  UserCircle,
  Leaf,
  Search,
  MapPin,
  Clock,
  Package,
} from 'lucide-react'

const initialDonations = [
  {
    id: 1,
    food: 'Vegetable Rice',
    donor: 'Rahul Sharma',
    quantity: '30 meals',
    location: 'Jayanagar',
    date: '01 Dec 2026',
    status: 'Available',
  },
  {
    id: 2,
    food: 'Fresh Bread',
    donor: 'Sunrise Bakery',
    quantity: '20 packets',
    location: 'BTM Layout',
    date: '01 Dec 2026',
    status: 'Claimed',
  },
  {
    id: 3,
    food: 'Fruit Salad',
    donor: 'Green Cafe',
    quantity: '15 boxes',
    location: 'JP Nagar',
    date: '30 Nov 2026',
    status: 'Delivered',
  },
  {
    id: 4,
    food: 'Chapati and Curry',
    donor: 'Ananya Foods',
    quantity: '40 meals',
    location: 'Banashankari',
    date: '30 Nov 2026',
    status: 'Available',
  },
  {
    id: 5,
    food: 'Lemon Rice',
    donor: 'Rahul Sharma',
    quantity: '25 meals',
    location: 'Vijayanagar',
    date: '29 Nov 2026',
    status: 'Expired',
  },
]

const menuItems = [
  { label: 'Dashboard', path: '/admin', icon: LayoutDashboard },
  { label: 'User Management', path: '/admin/users', icon: Users },
  { label: 'Donation Management', path: '/admin/donations', icon: Utensils },
  { label: 'Food Safety Review', path: '/admin/reviews', icon: ShieldCheck },
  { label: 'Delivery Monitoring', path: '/admin/deliveries', icon: Truck },
  { label: 'Reports', path: '/admin/reports', icon: BarChart3 },
]

function DonationManagement() {
  const [donations, setDonations] = useState(initialDonations)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')

  const filteredDonations = donations.filter((donation) => {
    const matchesSearch =
      donation.food.toLowerCase().includes(search.toLowerCase()) ||
      donation.donor.toLowerCase().includes(search.toLowerCase()) ||
      donation.location.toLowerCase().includes(search.toLowerCase())

    const matchesStatus = filter === 'All' || donation.status === filter

    return matchesSearch && matchesStatus
  })

  const updateStatus = (id, status) => {
    setDonations((current) =>
      current.map((donation) =>
        donation.id === id ? { ...donation, status } : donation
      )
    )
  }

  const statusColors = {
    Available: 'bg-green-50 text-green-700',
    Claimed: 'bg-blue-50 text-blue-700',
    Delivered: 'bg-purple-50 text-purple-700',
    Expired: 'bg-red-50 text-red-600',
  }

  const availableCount = donations.filter((d) => d.status === 'Available').length
  const claimedCount = donations.filter((d) => d.status === 'Claimed').length
  const deliveredCount = donations.filter((d) => d.status === 'Delivered').length

  return (
    <div className="min-h-screen bg-[#f7faf7] md:flex">
      <aside className="w-full bg-[#174d38] p-6 text-white md:min-h-screen md:w-64">
        <div className="mb-10 flex items-center gap-3">
          <div className="rounded-xl bg-white/15 p-2">
            <Leaf size={25} />
          </div>
          <div>
            <h1 className="text-xl font-bold">ShareBite</h1>
            <p className="text-xs text-green-100">Admin Panel</p>
          </div>
        </div>

        <nav className="space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon
            const active = item.path === '/admin/donations'

            return (
              <Link
                key={item.label}
                to={item.path}
                className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
                  active
                    ? 'bg-white font-semibold text-[#174d38]'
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

      <main className="min-w-0 flex-1 p-5 md:p-8">
        <header className="mb-8 flex items-center justify-between">
          <div>
            <p className="text-sm text-gray-500">Admin / Donations</p>
            <h2 className="mt-1 text-2xl font-bold text-gray-800 md:text-3xl">
              Donation Management
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Monitor and manage all food donations.
            </p>
          </div>

          <div className="flex items-center gap-4">
            <Bell className="text-gray-500" />
            <UserCircle size={30} className="text-[#174d38]" />
          </div>
        </header>

        <section className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <Package className="mb-3 text-[#174d38]" />
            <p className="text-sm text-gray-500">Total Donations</p>
            <h3 className="mt-1 text-3xl font-bold text-gray-800">{donations.length}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <Package className="mb-3 text-green-600" />
            <p className="text-sm text-gray-500">Available</p>
            <h3 className="mt-1 text-3xl font-bold text-green-700">{availableCount}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <Clock className="mb-3 text-blue-600" />
            <p className="text-sm text-gray-500">Claimed</p>
            <h3 className="mt-1 text-3xl font-bold text-blue-700">{claimedCount}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <Package className="mb-3 text-purple-600" />
            <p className="text-sm text-gray-500">Delivered</p>
            <h3 className="mt-1 text-3xl font-bold text-purple-700">{deliveredCount}</h3>
          </div>
        </section>

        <section className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div className="mb-5 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
            <div>
              <h3 className="text-lg font-bold text-gray-800">All Donations</h3>
              <p className="text-sm text-gray-500">
                Search and update donation status.
              </p>
            </div>

            <div className="relative w-full lg:w-72">
              <Search
                size={18}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
              />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search food, donor or location..."
                className="w-full rounded-xl border border-gray-200 py-3 pl-10 pr-4 text-sm outline-none focus:border-green-600"
              />
            </div>
          </div>

          <div className="mb-5 flex flex-wrap gap-2">
            {['All', 'Available', 'Claimed', 'Delivered', 'Expired'].map((status) => (
              <button
                key={status}
                onClick={() => setFilter(status)}
                className={`rounded-full px-4 py-2 text-sm font-medium transition ${
                  filter === status
                    ? 'bg-[#174d38] text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {status}
              </button>
            ))}
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[850px] text-left">
              <thead>
                <tr className="border-b border-gray-100 text-xs uppercase text-gray-400">
                  <th className="px-4 py-4">Food Donation</th>
                  <th className="px-4 py-4">Donor</th>
                  <th className="px-4 py-4">Quantity</th>
                  <th className="px-4 py-4">Location</th>
                  <th className="px-4 py-4">Date</th>
                  <th className="px-4 py-4">Status</th>
                  <th className="px-4 py-4">Update</th>
                </tr>
              </thead>

              <tbody>
                {filteredDonations.map((donation) => (
                  <tr key={donation.id} className="border-b border-gray-50 hover:bg-gray-50">
                    <td className="px-4 py-4 font-semibold text-gray-800">
                      {donation.food}
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-600">
                      {donation.donor}
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-600">
                      {donation.quantity}
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-600">
                      <span className="inline-flex items-center gap-1">
                        <MapPin size={14} />
                        {donation.location}
                      </span>
                    </td>
                    <td className="px-4 py-4 text-sm text-gray-600">
                      {donation.date}
                    </td>
                    <td className="px-4 py-4">
                      <span className={`rounded-full px-3 py-1 text-xs font-medium ${statusColors[donation.status]}`}>
                        {donation.status}
                      </span>
                    </td>
                    <td className="px-4 py-4">
                      <select
                        value={donation.status}
                        onChange={(e) => updateStatus(donation.id, e.target.value)}
                        className="rounded-lg border border-gray-200 px-2 py-2 text-xs outline-none focus:border-green-600"
                      >
                        {['Available', 'Claimed', 'Delivered', 'Expired'].map((status) => (
                          <option key={status} value={status}>{status}</option>
                        ))}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {filteredDonations.length === 0 && (
              <p className="py-10 text-center text-sm text-gray-500">
                No donations found.
              </p>
            )}
          </div>
        </section>
      </main>
    </div>
  )
}

export default DonationManagement
