
import { useState } from 'react'
import {
  LayoutDashboard,
  Users,
  Package,
  ShieldCheck,
  Truck,
  BarChart3,
  TrendingUp,
  Utensils,
  Heart,
  Download,
} from 'lucide-react'

const reportData = {
  Week: {
    donations: 86,
    meals: 1240,
    volunteers: 32,
    deliveries: 74,
    chart: [35, 55, 42, 70, 60, 85, 100],
  },
  Month: {
    donations: 342,
    meals: 4860,
    volunteers: 48,
    deliveries: 298,
    chart: [45, 65, 50, 80, 70, 90, 100],
  },
  Year: {
    donations: 2840,
    meals: 38600,
    volunteers: 126,
    deliveries: 2490,
    chart: [30, 50, 65, 45, 75, 85, 100],
  },
}

const menuItems = [
  { name: 'Dashboard', icon: LayoutDashboard, path: '/admin' },
  { name: 'User Management', icon: Users, path: '/admin/users' },
  { name: 'Donation Management', icon: Package, path: '/admin/donations' },
  { name: 'Food Safety Review', icon: ShieldCheck, path: '/admin/reviews' },
  { name: 'Delivery Monitoring', icon: Truck, path: '/admin/deliveries' },
  { name: 'Reports', icon: BarChart3, path: '/admin/reports' },
]

function Reports() {
  const [period, setPeriod] = useState('Month')
  const data = reportData[period]

  const stats = [
    {
      title: 'Total Donations',
      value: data.donations.toLocaleString(),
      icon: Package,
      color: 'bg-blue-100 text-blue-700',
    },
    {
      title: 'Meals Rescued',
      value: data.meals.toLocaleString(),
      icon: Utensils,
      color: 'bg-green-100 text-green-700',
    },
    {
      title: 'Active Volunteers',
      value: data.volunteers.toLocaleString(),
      icon: Users,
      color: 'bg-purple-100 text-purple-700',
    },
    {
      title: 'Completed Deliveries',
      value: data.deliveries.toLocaleString(),
      icon: Truck,
      color: 'bg-orange-100 text-orange-700',
    },
  ]

  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

  return (
    <div className="min-h-screen bg-[#f7faf7] md:flex">
      <aside className="w-full bg-[#174d38] p-5 text-white md:min-h-screen md:w-64">
        <h1 className="mb-1 text-2xl font-bold">ShareBite</h1>
        <p className="mb-8 text-sm text-green-100">Admin Panel</p>

        <nav className="space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon
            const active = item.name === 'Reports'

            return (
              <a
                key={item.name}
                href={item.path}
                className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
                  active
                    ? 'bg-white font-semibold text-[#174d38]'
                    : 'text-green-50 hover:bg-white/10'
                }`}
              >
                <Icon size={19} />
                {item.name}
              </a>
            )
          })}
        </nav>
      </aside>

      <main className="min-w-0 flex-1 p-5 md:p-8">
        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-bold text-gray-800">
              Reports & Analytics
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Track food donations and platform activity
            </p>
          </div>

          <select
            value={period}
            onChange={(e) => setPeriod(e.target.value)}
            className="rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none"
          >
            <option value="Week">This Week</option>
            <option value="Month">This Month</option>
            <option value="Year">This Year</option>
          </select>
        </div>

        <div className="mb-8 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat) => {
            const Icon = stat.icon

            return (
              <div
                key={stat.title}
                className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm"
              >
                <div className="flex items-center justify-between">
                  <p className="text-sm text-gray-500">{stat.title}</p>
                  <div className={`rounded-xl p-3 ${stat.color}`}>
                    <Icon size={21} />
                  </div>
                </div>
                <h3 className="mt-4 text-3xl font-bold text-gray-800">
                  {stat.value}
                </h3>
                <p className="mt-2 text-xs text-gray-400">
                  Sample {period.toLowerCase()} report data
                </p>
              </div>
            )
          })}
        </div>

        <div className="grid gap-6 xl:grid-cols-3">
          <section className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm xl:col-span-2">
            <div className="mb-6">
              <h3 className="text-lg font-bold text-gray-800">
                Donation Activity
              </h3>
              <p className="text-sm text-gray-500">
                Illustrative activity across the week
              </p>
            </div>

            <div className="flex h-64 items-end justify-around gap-3 border-b border-gray-100 px-2">
              {data.chart.map((height, index) => (
                <div
                  key={days[index]}
                  className="flex h-full flex-1 flex-col items-center justify-end gap-2"
                >
                  <div
                    className="w-full max-w-12 rounded-t-lg bg-[#3b8b62] transition-all"
                    style={{ height: `${height}%` }}
                  />
                  <span className="pb-2 text-xs text-gray-500">
                    {days[index]}
                  </span>
                </div>
              ))}
            </div>
          </section>

          <section className="rounded-2xl border border-gray-100 bg-white p-6 shadow-sm">
            <h3 className="text-lg font-bold text-gray-800">
              Platform Impact
            </h3>
            <p className="mb-6 text-sm text-gray-500">
              Community contribution summary
            </p>

            <div className="space-y-6">
              <div className="flex items-center gap-3">
                <div className="rounded-xl bg-green-100 p-3 text-green-700">
                  <Heart size={21} />
                </div>
                <div>
                  <p className="text-sm text-gray-500">Meals rescued</p>
                  <p className="font-bold text-gray-800">
                    {data.meals.toLocaleString()} meals
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="rounded-xl bg-blue-100 p-3 text-blue-700">
                  <Package size={21} />
                </div>
                <div>
                  <p className="text-sm text-gray-500">Food donations</p>
                  <p className="font-bold text-gray-800">
                    {data.donations} donations
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="rounded-xl bg-orange-100 p-3 text-orange-700">
                  <TrendingUp size={21} />
                </div>
                <div>
                  <p className="text-sm text-gray-500">Delivery completion</p>
                  <p className="font-bold text-gray-800">
                    {Math.round((data.deliveries / data.donations) * 100)}%
                  </p>
                </div>
              </div>
            </div>
          </section>
        </div>

        <div className="mt-6 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
          These are demonstration figures for the frontend. They are not
          connected to live database records yet.
        </div>
      </main>
    </div>
  )
}

export default Reports
