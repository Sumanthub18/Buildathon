
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  Users,
  Utensils,
  ShieldCheck,
  Truck,
  BarChart3,
  Search,
  Bell,
  UserCircle,
  CheckCircle,
  XCircle,
  Leaf,
} from 'lucide-react'

const initialUsers = [
  { id: 1, name: 'Rahul Sharma', email: 'rahul@example.com', role: 'Donor', status: 'Active' },
  { id: 2, name: 'Green Earth NGO', email: 'greenearth@example.com', role: 'NGO', status: 'Active' },
  { id: 3, name: 'Priya Kumar', email: 'priya@example.com', role: 'Volunteer', status: 'Active' },
  { id: 4, name: 'Fresh Foods', email: 'freshfoods@example.com', role: 'Donor', status: 'Inactive' },
  { id: 5, name: 'Helping Hands', email: 'helpinghands@example.com', role: 'NGO', status: 'Active' },
  { id: 6, name: 'Arjun Rao', email: 'arjun@example.com', role: 'Volunteer', status: 'Inactive' },
]

const menuItems = [
  { label: 'Dashboard', path: '/admin', icon: LayoutDashboard },
  { label: 'User Management', path: '/admin/users', icon: Users },
  { label: 'Donation Management', path: '/admin/donations', icon: Utensils },
  { label: 'Food Safety Review', path: '/admin/reviews', icon: ShieldCheck },
  { label: 'Delivery Monitoring', path: '/admin/deliveries', icon: Truck },
  { label: 'Reports', path: '/admin/reports', icon: BarChart3 },
]

function UserManagement() {
  const [users, setUsers] = useState(initialUsers)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')

  const filteredUsers = users.filter((user) => {
    const matchesSearch =
      user.name.toLowerCase().includes(search.toLowerCase()) ||
      user.email.toLowerCase().includes(search.toLowerCase())

    const matchesRole = filter === 'All' || user.role === filter

    return matchesSearch && matchesRole
  })

  const toggleStatus = (id) => {
    setUsers((currentUsers) =>
      currentUsers.map((user) =>
        user.id === id
          ? { ...user, status: user.status === 'Active' ? 'Inactive' : 'Active' }
          : user
      )
    )
  }

  const activeCount = users.filter((user) => user.status === 'Active').length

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
            const active = item.path === '/admin/users'

            return (
              <Link
                key={item.label}
                to={item.path}
                className={`flex items-center gap-3 rounded-xl px-4 py-3 text-sm transition ${
                  active
                    ? 'bg-white text-[#174d38] font-semibold'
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
            <p className="text-sm text-gray-500">Admin / Users</p>
            <h2 className="mt-1 text-2xl font-bold text-gray-800 md:text-3xl">
              User Management
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Manage and monitor registered ShareBite users.
            </p>
          </div>

          <div className="flex items-center gap-4">
            <Bell className="text-gray-500" />
            <UserCircle size={30} className="text-[#174d38]" />
          </div>
        </header>

        <section className="mb-6 grid gap-4 sm:grid-cols-2">
          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-500">Total Users</p>
            <h3 className="mt-2 text-3xl font-bold text-gray-800">{users.length}</h3>
            <p className="mt-1 text-xs text-gray-400">Registered accounts</p>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-500">Active Users</p>
            <h3 className="mt-2 text-3xl font-bold text-green-700">{activeCount}</h3>
            <p className="mt-1 text-xs text-gray-400">Currently active accounts</p>
          </div>
        </section>

        <section className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div className="mb-5 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
            <div>
              <h3 className="text-lg font-bold text-gray-800">Registered Users</h3>
              <p className="text-sm text-gray-500">
                Search, filter and manage user accounts.
              </p>
            </div>

            <div className="relative w-full lg:w-72">
              <Search
                size={18}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
              />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search name or email..."
                className="w-full rounded-xl border border-gray-200 py-3 pl-10 pr-4 text-sm outline-none focus:border-green-600"
              />
            </div>
          </div>

          <div className="mb-5 flex flex-wrap gap-2">
            {['All', 'Donor', 'NGO', 'Volunteer'].map((role) => (
              <button
                key={role}
                onClick={() => setFilter(role)}
                className={`rounded-full px-5 py-2 text-sm font-medium transition ${
                  filter === role
                    ? 'bg-[#174d38] text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {role}
              </button>
            ))}
          </div>

          <div className="overflow-x-auto">
            <table className="w-full min-w-[650px] text-left">
              <thead>
                <tr className="border-b border-gray-100 text-xs uppercase text-gray-400">
                  <th className="px-4 py-4">User</th>
                  <th className="px-4 py-4">Role</th>
                  <th className="px-4 py-4">Status</th>
                  <th className="px-4 py-4">Action</th>
                </tr>
              </thead>

              <tbody>
                {filteredUsers.map((user) => (
                  <tr key={user.id} className="border-b border-gray-50 hover:bg-gray-50">
                    <td className="px-4 py-4">
                      <p className="font-semibold text-gray-800">{user.name}</p>
                      <p className="text-sm text-gray-500">{user.email}</p>
                    </td>

                    <td className="px-4 py-4">
                      <span className="rounded-full bg-green-50 px-3 py-1 text-xs font-medium text-green-800">
                        {user.role}
                      </span>
                    </td>

                    <td className="px-4 py-4">
                      <span
                        className={`inline-flex items-center gap-1 rounded-full px-3 py-1 text-xs font-medium ${
                          user.status === 'Active'
                            ? 'bg-green-50 text-green-700'
                            : 'bg-red-50 text-red-600'
                        }`}
                      >
                        {user.status === 'Active' ? (
                          <CheckCircle size={13} />
                        ) : (
                          <XCircle size={13} />
                        )}
                        {user.status}
                      </span>
                    </td>

                    <td className="px-4 py-4">
                      <button
                        onClick={() => toggleStatus(user.id)}
                        className={`rounded-lg px-3 py-2 text-xs font-semibold ${
                          user.status === 'Active'
                            ? 'bg-red-50 text-red-600 hover:bg-red-100'
                            : 'bg-green-50 text-green-700 hover:bg-green-100'
                        }`}
                      >
                        {user.status === 'Active' ? 'Deactivate' : 'Activate'}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {filteredUsers.length === 0 && (
              <p className="py-10 text-center text-sm text-gray-500">
                No users found.
              </p>
            )}
          </div>
        </section>
      </main>
    </div>
  )
}

export default UserManagement
