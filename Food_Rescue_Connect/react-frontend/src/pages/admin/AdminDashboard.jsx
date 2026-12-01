
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  Users,
  Utensils,
  ClipboardList,
  CheckCircle,
  Clock,
  XCircle,
  TrendingUp,
  ShieldCheck,
  ArrowRight,
  Heart,
  Truck,
} from 'lucide-react'

function AdminDashboard() {
  const stats = [
    {
      title: 'Total Users',
      value: '248',
      detail: 'Donors, NGOs and volunteers',
      icon: Users,
      color: 'bg-blue-100 text-blue-700',
    },
    {
      title: 'Total Donations',
      value: '186',
      detail: 'Food listings created',
      icon: Utensils,
      color: 'bg-green-100 text-green-700',
    },
    {
      title: 'Pending Reviews',
      value: '12',
      detail: 'Waiting for admin review',
      icon: Clock,
      color: 'bg-yellow-100 text-yellow-700',
    },
    {
      title: 'Completed Deliveries',
      value: '134',
      detail: 'Successfully delivered',
      icon: CheckCircle,
      color: 'bg-purple-100 text-purple-700',
    },
  ]

  const recentDonations = [
    {
      id: 1,
      food: 'Vegetable Rice',
      donor: 'Green Leaf Restaurant',
      quantity: '30 meals',
      status: 'Pending Review',
      color: 'bg-yellow-100 text-yellow-700',
    },
    {
      id: 2,
      food: 'Fresh Fruits',
      donor: 'Fresh Mart',
      quantity: '15 kg',
      status: 'Approved',
      color: 'bg-green-100 text-green-700',
    },
    {
      id: 3,
      food: 'Chapati and Curry',
      donor: 'City Food Center',
      quantity: '40 meals',
      status: 'Pending Review',
      color: 'bg-yellow-100 text-yellow-700',
    },
    {
      id: 4,
      food: 'Chicken Biryani',
      donor: 'Royal Kitchen',
      quantity: '20 meals',
      status: 'Rejected',
      color: 'bg-red-100 text-red-700',
    },
  ]

  const menuItems = [
    { label: 'Dashboard', path: '/admin', icon: LayoutDashboard },
    { label: 'User Management', path: '/admin/users', icon: Users },
    { label: 'Donation Management', path: '/admin/donations', icon: Utensils },
    { label: 'Food Safety Review', path: '/admin/reviews', icon: ShieldCheck },
    { label: 'Delivery Monitoring', path: '/admin/deliveries', icon: Truck },
    { label: 'Reports', path: '/admin/reports', icon: TrendingUp },
  ]

  return (
    <div className="min-h-screen bg-[#f7faf7] md:flex">
      <aside className="w-full bg-[#174d38] p-6 text-white md:min-h-screen md:w-64">
        <div className="mb-10">
          <h1 className="text-2xl font-bold">ShareBite</h1>
          <p className="mt-1 text-sm text-green-100">Admin Portal</p>
        </div>

        <nav className="space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon

            return (
              <Link
                key={item.label}
                to={item.path}
                className={`flex items-center gap-3 rounded-xl px-4 py-3 ${
                  item.path === '/admin'
                    ? 'bg-white text-[#174d38]'
                    : 'text-green-100 hover:bg-white/10'
                }`}
              >
                <Icon size={19} />
                {item.label}
              </Link>
            )
          })}

          <Link
            to="/"
            className="mt-8 flex items-center gap-3 rounded-xl px-4 py-3 text-green-100 hover:bg-white/10"
          >
            <XCircle size={19} />
            Logout
          </Link>
        </nav>
      </aside>

      <main className="min-w-0 flex-1 p-5 md:p-10">
        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-3xl font-bold text-gray-800">
              Admin Dashboard
            </h2>
            <p className="mt-2 text-gray-500">
              Monitor and manage ShareBite activities.
            </p>
          </div>

          <div className="flex items-center gap-3 rounded-xl bg-white px-4 py-3 shadow-sm">
            <div className="rounded-full bg-green-100 p-2">
              <ShieldCheck className="text-green-700" size={20} />
            </div>
            <div>
              <p className="text-sm font-semibold text-gray-800">
                Administrator
              </p>
              <p className="text-xs text-gray-500">Admin Account</p>
            </div>
          </div>
        </div>

        <div className="mb-8 rounded-2xl bg-gradient-to-r from-[#174d38] to-[#2d805b] p-7 text-white">
          <div className="flex flex-wrap items-center justify-between gap-5">
            <div>
              <p className="mb-2 text-green-100">Platform Overview</p>
              <h3 className="text-2xl font-bold">
                Welcome to ShareBite Admin!
              </h3>
              <p className="mt-2 max-w-xl text-sm text-green-100">
                Manage food donations, review food safety and help ensure
                surplus food reaches people who need it.
              </p>
            </div>
            <div className="rounded-2xl bg-white/10 p-4">
              <Heart size={42} />
            </div>
          </div>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat) => {
            const Icon = stat.icon

            return (
              <div
                key={stat.title}
                className="rounded-2xl bg-white p-5 shadow-sm"
              >
                <div className="flex items-center justify-between">
                  <div className={`rounded-xl p-3 ${stat.color}`}>
                    <Icon size={23} />
                  </div>
                  <ArrowRight size={18} className="text-gray-300" />
                </div>

                <h3 className="mt-5 text-3xl font-bold text-gray-800">
                  {stat.value}
                </h3>
                <p className="mt-1 font-medium text-gray-700">
                  {stat.title}
                </p>
                <p className="mt-1 text-xs text-gray-400">
                  {stat.detail}
                </p>
              </div>
            )
          })}
        </div>

        <div className="mt-8 grid gap-6 xl:grid-cols-3">
          <div className="rounded-2xl bg-white p-6 shadow-sm xl:col-span-2">
            <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h3 className="text-lg font-bold text-gray-800">
                  Recent Donations
                </h3>
                <p className="mt-1 text-sm text-gray-500">
                  Latest food listings on the platform
                </p>
              </div>

              <Link
                to="/admin/donations"
                className="text-sm font-semibold text-green-700 hover:underline"
              >
                View All
              </Link>
            </div>

            <div className="space-y-4">
              {recentDonations.map((donation) => (
                <div
                  key={donation.id}
                  className="flex flex-wrap items-center justify-between gap-3 border-b border-gray-100 pb-4 last:border-0 last:pb-0"
                >
                  <div>
                    <p className="font-semibold text-gray-800">
                      {donation.food}
                    </p>
                    <p className="mt-1 text-sm text-gray-500">
                      {donation.donor} · {donation.quantity}
                    </p>
                  </div>

                  <span
                    className={`rounded-full px-3 py-1 text-xs font-semibold ${donation.color}`}
                  >
                    {donation.status}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl bg-white p-6 shadow-sm">
            <h3 className="mb-2 text-lg font-bold text-gray-800">
              Quick Actions
            </h3>
            <p className="mb-5 text-sm text-gray-500">
              Manage important platform activities.
            </p>

            <div className="space-y-3">
              <Link
                to="/admin/reviews"
                className="flex items-center gap-3 rounded-xl bg-green-50 p-4 text-green-800 hover:bg-green-100"
              >
                <ShieldCheck size={21} />
                <span className="flex-1 text-sm font-semibold">
                  Review Donations
                </span>
                <ArrowRight size={17} />
              </Link>

              <Link
                to="/admin/users"
                className="flex items-center gap-3 rounded-xl bg-blue-50 p-4 text-blue-800 hover:bg-blue-100"
              >
                <Users size={21} />
                <span className="flex-1 text-sm font-semibold">
                  Manage Users
                </span>
                <ArrowRight size={17} />
              </Link>

              <Link
                to="/admin/reports"
                className="flex items-center gap-3 rounded-xl bg-purple-50 p-4 text-purple-800 hover:bg-purple-100"
              >
                <TrendingUp size={21} />
                <span className="flex-1 text-sm font-semibold">
                  View Reports
                </span>
                <ArrowRight size={17} />
              </Link>

              <Link
                to="/admin/deliveries"
                className="flex items-center gap-3 rounded-xl bg-orange-50 p-4 text-orange-800 hover:bg-orange-100"
              >
                <Truck size={21} />
                <span className="flex-1 text-sm font-semibold">
                  Monitor Deliveries
                </span>
                <ArrowRight size={17} />
              </Link>
            </div>
          </div>
        </div>

        <p className="mt-6 text-xs text-gray-400">
          Demo dashboard: Statistics and donation records are sample data.
          Live platform information will be connected to the backend later.
        </p>
      </main>
    </div>
  )
}

export default AdminDashboard
