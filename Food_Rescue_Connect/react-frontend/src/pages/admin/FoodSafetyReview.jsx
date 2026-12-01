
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
  Clock,
  CheckCircle,
  XCircle,
  AlertTriangle,
  CalendarDays,
} from 'lucide-react'

const initialReviews = [
  {
    id: 1,
    food: 'Vegetable Rice',
    donor: 'Rahul Sharma',
    category: 'Cooked Food',
    prepared: '01 Dec 2026, 10:00 AM',
    expires: '01 Dec 2026, 4:00 PM',
    condition: 'Pending Review',
    notes: 'Freshly prepared and stored in sealed containers.',
  },
  {
    id: 2,
    food: 'Fresh Bread',
    donor: 'Sunrise Bakery',
    category: 'Bakery',
    prepared: '01 Dec 2026, 8:00 AM',
    expires: '02 Dec 2026, 8:00 AM',
    condition: 'Pending Review',
    notes: 'Packed and ready for distribution.',
  },
  {
    id: 3,
    food: 'Fruit Salad',
    donor: 'Green Cafe',
    category: 'Fresh Food',
    prepared: '30 Nov 2026, 9:00 AM',
    expires: '30 Nov 2026, 3:00 PM',
    condition: 'Approved',
    notes: 'Stored under refrigeration.',
  },
  {
    id: 4,
    food: 'Chapati and Curry',
    donor: 'Ananya Foods',
    category: 'Cooked Food',
    prepared: '01 Dec 2026, 7:00 AM',
    expires: '01 Dec 2026, 11:00 AM',
    condition: 'Rejected',
    notes: 'Reported storage temperature concern.',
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

function FoodSafetyReview() {
  const [reviews, setReviews] = useState(initialReviews)
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')

  const updateReview = (id, condition) => {
    setReviews((current) =>
      current.map((review) =>
        review.id === id ? { ...review, condition } : review
      )
    )
  }

  const filteredReviews = reviews.filter((review) => {
    const matchesSearch =
      review.food.toLowerCase().includes(search.toLowerCase()) ||
      review.donor.toLowerCase().includes(search.toLowerCase())

    const matchesFilter = filter === 'All' || review.condition === filter

    return matchesSearch && matchesFilter
  })

  const pendingCount = reviews.filter((r) => r.condition === 'Pending Review').length
  const approvedCount = reviews.filter((r) => r.condition === 'Approved').length
  const rejectedCount = reviews.filter((r) => r.condition === 'Rejected').length

  const conditionStyle = {
    'Pending Review': 'bg-yellow-50 text-yellow-700',
    Approved: 'bg-green-50 text-green-700',
    Rejected: 'bg-red-50 text-red-600',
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
            const active = item.path === '/admin/reviews'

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
            <p className="text-sm text-gray-500">Admin / Food Safety</p>
            <h2 className="mt-1 text-2xl font-bold text-gray-800 md:text-3xl">
              Food Safety Review
            </h2>
            <p className="mt-1 text-sm text-gray-500">
              Review food information before distribution.
            </p>
          </div>

          <div className="flex items-center gap-4">
            <Bell className="text-gray-500" />
            <UserCircle size={30} className="text-[#174d38]" />
          </div>
        </header>

        <section className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <ShieldCheck className="mb-3 text-[#174d38]" />
            <p className="text-sm text-gray-500">Total Reviews</p>
            <h3 className="mt-1 text-3xl font-bold text-gray-800">{reviews.length}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <Clock className="mb-3 text-yellow-600" />
            <p className="text-sm text-gray-500">Pending Review</p>
            <h3 className="mt-1 text-3xl font-bold text-yellow-700">{pendingCount}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <CheckCircle className="mb-3 text-green-600" />
            <p className="text-sm text-gray-500">Approved</p>
            <h3 className="mt-1 text-3xl font-bold text-green-700">{approvedCount}</h3>
          </div>

          <div className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
            <XCircle className="mb-3 text-red-500" />
            <p className="text-sm text-gray-500">Rejected</p>
            <h3 className="mt-1 text-3xl font-bold text-red-600">{rejectedCount}</h3>
          </div>
        </section>

        <div className="mb-6 flex items-start gap-3 rounded-2xl border border-yellow-100 bg-yellow-50 p-4">
          <AlertTriangle className="mt-1 shrink-0 text-yellow-700" size={20} />
          <div>
            <h3 className="font-semibold text-yellow-900">Food safety reminder</h3>
            <p className="mt-1 text-sm text-yellow-800">
              Review preparation time, expiry information, packaging and storage
              details before making an approval decision. This demo does not
              independently verify food safety.
            </p>
          </div>
        </div>

        <section className="rounded-2xl border border-gray-100 bg-white p-5 shadow-sm">
          <div className="mb-5 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
            <div>
              <h3 className="text-lg font-bold text-gray-800">Food Review Queue</h3>
              <p className="text-sm text-gray-500">
                Check donation details and record review decisions.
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
                placeholder="Search food or donor..."
                className="w-full rounded-xl border border-gray-200 py-3 pl-10 pr-4 text-sm outline-none focus:border-green-600"
              />
            </div>
          </div>

          <div className="mb-5 flex flex-wrap gap-2">
            {['All', 'Pending Review', 'Approved', 'Rejected'].map((status) => (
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
            {filteredReviews.map((review) => (
              <div
                key={review.id}
                className="rounded-xl border border-gray-100 p-4 transition hover:border-green-200"
              >
                <div className="flex flex-col justify-between gap-4 lg:flex-row">
                  <div className="flex-1">
                    <div className="mb-2 flex flex-wrap items-center gap-3">
                      <h4 className="text-lg font-bold text-gray-800">{review.food}</h4>
                      <span className={`rounded-full px-3 py-1 text-xs font-medium ${conditionStyle[review.condition]}`}>
                        {review.condition}
                      </span>
                    </div>

                    <p className="text-sm text-gray-500">
                      Donor: <span className="font-medium text-gray-700">{review.donor}</span>
                    </p>
                    <p className="mt-1 text-sm text-gray-500">
                      Category: <span className="font-medium text-gray-700">{review.category}</span>
                    </p>

                    <div className="mt-4 grid gap-3 sm:grid-cols-2">
                      <div className="flex items-center gap-2 text-sm text-gray-600">
                        <CalendarDays size={16} className="text-green-700" />
                        <span>Prepared: {review.prepared}</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm text-gray-600">
                        <Clock size={16} className="text-orange-600" />
                        <span>Expires: {review.expires}</span>
                      </div>
                    </div>

                    <p className="mt-4 rounded-lg bg-gray-50 p-3 text-sm text-gray-600">
                      <span className="font-semibold">Notes:</span> {review.notes}
                    </p>
                  </div>

                  <div className="flex shrink-0 flex-wrap items-start gap-2 lg:flex-col">
                    <button
                      onClick={() => updateReview(review.id, 'Approved')}
                      disabled={review.condition === 'Approved'}
                      className="flex items-center gap-2 rounded-lg bg-green-50 px-4 py-2 text-sm font-semibold text-green-700 hover:bg-green-100 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      <CheckCircle size={16} />
                      Approve
                    </button>

                    <button
                      onClick={() => updateReview(review.id, 'Rejected')}
                      disabled={review.condition === 'Rejected'}
                      className="flex items-center gap-2 rounded-lg bg-red-50 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-100 disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      <XCircle size={16} />
                      Reject
                    </button>

                    {review.condition !== 'Pending Review' && (
                      <button
                        onClick={() => updateReview(review.id, 'Pending Review')}
                        className="rounded-lg bg-gray-100 px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-200"
                      >
                        Reset Review
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}

            {filteredReviews.length === 0 && (
              <p className="py-10 text-center text-sm text-gray-500">
                No food reviews found.
              </p>
            )}
          </div>
        </section>
      </main>
    </div>
  )
}

export default FoodSafetyReview
