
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
  CheckCircle,
  Package,
  Navigation,
  AlertTriangle,
} from 'lucide-react'

const initialDeliveries = [
  {
    id: 'SB001',
    food: 'Vegetable Rice',
    donor: 'Rahul Sharma',
    ngo: 'Helping Hands NGO',
    volunteer: 'Priya Kumar',
    pickup: 'Jayanagar',
    destination: 'BTM Layout',
    time: '11:30 AM',
    status: 'In Transit',
  },
  {
    id: 'SB002',
    food: 'Fresh Bread',
    donor: 'Sunrise Bakery',
    ngo: 'Green Earth NGO',
    volunteer: 'Arjun Rao',
    pickup: 'BTM Layout',
    destination: 'JP Nagar',
    time: '12:00 PM',
    status: 'Picked Up',
  },
  {
    id: 'SB003',
    food: 'Fruit Salad',
    donor: 'Green Cafe',
    ngo: 'Helping Hands NGO',
    volunteer: 'Sneha R',
    pickup: 'Jayanagar',
    destination: 'Banashankari',
    time: '10:30 AM',
    status: 'Delivered',
  },
  {
    id: 'SB004',
    food: 'Chapati and Curry',
    donor: 'Ananya Foods',
    ngo: 'Hope Foundation',
    volunteer: 'Not Assigned',
    pickup: 'Vijayanagar',
    destination: 'Rajajinagar',
    time: '12:30 PM',
    status: 'Pending',
  },
  {
    id: 'SB005',
    food: 'Lemon Rice',
    donor: 'Fresh Kitchen',
    ngo: 'Green Earth NGO',
    volunteer: 'Kiran S',
    pickup: 'Malleshwaram',
    destination: 'Yeshwanthpur',
    time: '9:00 AM',
    status: 'Delayed',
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

function DeliveryMonitoring() {
  const [deliveries, setDeliveries] = useState(initialDeliveries)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')

  const filteredDeliveries = deliveries.filter((delivery) => {
    const matchesSearch = [
      delivery.id,
      delivery.food,
      delivery.donor,
      delivery.ngo,
      delivery.volunteer,
    ].some((value) => value.toLowerCase().includes(search.toLowerCase()))

    const matchesStatus = filter === 'All' || delivery.status === filter

    return matchesSearch && matchesStatus
  })

  const updateStatus = (id, status) => {
    setDeliveries((current) =>
      current.map((delivery) =>
        delivery.id === id ? { ...delivery, status } : delivery
      )
    )
  }

  const activeCount = deliveries.filter(
    (d) => ['Pending', 'Picked Up', 'In Transit', 'Delayed'].includes(d.status)
  ).length

  const deliveredCount = deliveries.filter((d) => d.status === 'Delivered').length
  const delayedCount = deliveries.filter((d) => d.status === 'Delayed').length

  const statusColors = {
    Pending: 'bg-yellow-50 text-yellow-700',
    'Picked Up': 'bg-blue-50 text-blue-700',
    'In Transit': 'bg-indigo-50 text-indigo-700',
    Delivered: 'bg-green-50 text-green-700',
    Delayed: 'bg-red-50 text-red-600',
  }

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
            const active = item.path === '/admin/deliveries'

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
            <p className="text-sm text-gray-500">Admin / Deliveries</p>
            <h2 className="mt-1 text-2xl font-bold text-gray-800 md:text-3xl">
              Delivery Monitoring
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Monitor food pickup and delivery progress.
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
            <p className="text-sm text-gray-500">Total Deliveries</p>
            <h3 className="mt-1 text-3xl font-bold text-gray-800">{deliveries.length}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <Truck className="mb-3 text-blue-600" />
            <p className="text-sm text-gray-500">Active Deliveries</p>
            <h3 className="mt-1 text-3xl font-bold text-blue-700">{activeCount}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <CheckCircle className="mb-3 text-green-600" />
            <p className="text-sm text-gray-500">Delivered</p>
            <h3 className="mt-1 text-3xl font-bold text-green-700">{deliveredCount}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <AlertTriangle className="mb-3 text-red-500" />
            <p className="text-sm text-gray-500">Delayed</p>
            <h3 className="mt-1 text-3xl font-bold text-red-600">{delayedCount}</h3>
          </div>
        </section>

        <section className="mb-6 rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-center gap-2">
            <Navigation className="text-[#174d38]" />
            <h3 className="text-lg font-bold text-gray-800">Delivery Overview</h3>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl bg-green-50 p-4">
              <p className="text-sm text-green-800">Pickup</p>
              <p className="mt-1 font-semibold text-green-900">Donor location</p>
            </div>
            <div className="rounded-xl bg-blue-50 p-4">
              <p className="text-sm text-blue-800">Transport</p>
              <p className="mt-1 font-semibold text-blue-900">Volunteer assigned</p>
            </div>
            <div className="rounded-xl bg-purple-50 p-4">
              <p className="text-sm text-purple-800">Destination</p>
              <p className="mt-1 font-semibold text-purple-900">NGO location</p>
            </div>
          </div>
          <p className="mt-3 text-xs text-gray-400">
            This is a delivery workflow overview, not a live GPS map.
          </p>
        </section>

        <section className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div className="mb-5 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
            <div>
              <h3 className="text-lg font-bold text-gray-800">All Deliveries</h3>
              <p className="text-sm text-gray-500">
                Track volunteers and update delivery progress.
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
                placeholder="Search delivery or volunteer..."
                className="w-full rounded-xl border border-gray-200 py-3 pl-10 pr-4 text-sm outline-none focus:border-green-600"
              />
            </div>
          </div>

          <div className="mb-5 flex flex-wrap gap-2">
            {['All', 'Pending', 'Picked Up', 'In Transit', 'Delivered', 'Delayed'].map((status) => (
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

          <div className="space-y-4">
            {filteredDeliveries.map((delivery) => (
              <div
                key={delivery.id}
                className="rounded-xl border border-gray-100 p-4 hover:border-green-200"
              >
                <div className="flex flex-col justify-between gap-4 xl:flex-row xl:items-center">
                  <div className="flex-1">
                    <div className="mb-2 flex flex-wrap items-center gap-3">
                      <span className="text-xs font-bold text-gray-400">
                        #{delivery.id}
                      </span>
                      <h4 className="text-lg font-bold text-gray-800">{delivery.food}</h4>
                      <span className={`rounded-full px-3 py-1 text-xs font-medium ${statusColors[delivery.status]}`}>
                        {delivery.status}
                      </span>
                    </div>

                    <div className="grid gap-3 text-sm text-gray-600 sm:grid-cols-2">
                      <p>Donor: <span className="font-medium text-gray-800">{delivery.donor}</span></p>
                      <p>NGO: <span className="font-medium text-gray-800">{delivery.ngo}</span></p>
                      <p>Volunteer: <span className="font-medium text-gray-800">{delivery.volunteer}</span></p>
                      <p>Scheduled: <span className="font-medium text-gray-800">{delivery.time}</span></p>
                    </div>

                    <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
                      <span className="inline-flex items-center gap-1 text-green-700">
                        <MapPin size={15} /> {delivery.pickup}
                      </span>
                      <span className="text-gray-300">→</span>
                      <span className="inline-flex items-center gap-1 text-purple-700">
                        <MapPin size={15} /> {delivery.destination}
                      </span>
                    </div>
                  </div>

                  <div className="w-full shrink-0 xl:w-44">
                    <label className="mb-2 block text-xs font-semibold text-gray-500">
                      Update delivery status
                    </label>
                    <select
                      value={delivery.status}
                      onChange={(e) => updateStatus(delivery.id, e.target.value)}
                      className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-green-600"
                    >
                      {['Pending', 'Picked Up', 'In Transit', 'Delivered', 'Delayed'].map((status) => (
                        <option key={status} value={status}>{status}</option>
                      ))}
                    </select>
                  </div>
                </div>
              </div>
            ))}

            {filteredDeliveries.length === 0 && (
              <p className="py-10 text-center text-sm text-gray-500">
                No deliveries found.
              </p>
            )}
          </div>
        </section>
      </main>
    </div>
  )
}

export default DeliveryMonitoring
