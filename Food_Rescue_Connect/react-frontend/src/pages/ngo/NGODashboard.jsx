
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  Search,
  Package,
  History,
  Bell,
  Settings,
  LogOut,
  MapPin,
  Clock,
  ArrowRight,
  Heart,
  Leaf,
  Users,
  Split,
} from 'lucide-react'

const donations = [
  {
    id: 1,
    name: 'Vegetable Rice',
    category: 'Veg',
    quantity: '30 meals',
    location: 'Rajajinagar, Bengaluru',
    distance: '2.5 km away',
    time: 'Prepared 1 hour ago',
  },
  {
    id: 2,
    name: 'Chapati and Curry',
    category: 'Veg',
    quantity: '20 meals',
    location: 'Vijayanagar, Bengaluru',
    distance: '4 km away',
    time: 'Prepared 2 hours ago',
  },
  {
    id: 3,
    name: 'Chicken Biryani',
    category: 'Non-Veg',
    quantity: '25 meals',
    location: 'Malleshwaram, Bengaluru',
    distance: '5 km away',
    time: 'Prepared 30 minutes ago',
  },
]

function NGODashboard() {
  return (
    <div className="min-h-screen bg-[#f8faf7] flex">

      {/* Sidebar */}
      <aside className="hidden md:flex w-64 bg-[#174c35] text-white flex-col p-6">
        <h1 className="text-2xl font-bold mb-10">
          ShareBite<span className="text-green-300">.</span>
        </h1>

        <p className="text-xs uppercase tracking-wider text-green-200 mb-4">
          NGO Menu
        </p>

        <nav className="space-y-2">
          <Link to="/ngo" className="flex items-center gap-3 bg-white/15 rounded-xl px-4 py-3">
            <LayoutDashboard size={19} /> Dashboard
          </Link>

          <Link to="/ngo/browse" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Search size={19} /> Browse Donations
          </Link>

          <Link to="/ngo/requests" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Package size={19} /> My Requests
          </Link>

          <Link to="/ngo/split-allocation" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Split size={19} /> Split Allocation
          </Link>

          <Link to="/ngo/history" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <History size={19} /> Request History
          </Link>

          <Link to="/ngo/settings" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Settings size={19} /> Settings
          </Link>
        </nav>

        <Link to="/" className="flex items-center gap-3 mt-auto hover:bg-white/10 rounded-xl px-4 py-3">
          <LogOut size={19} /> Logout
        </Link>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-5 md:p-8">

        {/* Header */}
        <header className="flex justify-between items-center mb-8">
          <div>
            <p className="text-sm text-gray-500">NGO Portal</p>
            <h2 className="text-2xl font-bold text-[#174c35]">
              Dashboard
            </h2>
          </div>

          <button className="relative bg-white p-3 rounded-xl shadow-sm">
            <Bell size={21} className="text-[#174c35]" />
            <span className="absolute top-2 right-2 w-2 h-2 bg-red-500 rounded-full" />
          </button>
        </header>

        {/* Welcome Banner */}
        <section className="bg-[#174c35] text-white rounded-2xl p-6 md:p-8 mb-8">
          <p className="text-green-200 text-sm mb-2">
            Welcome back!
          </p>

          <h2 className="text-2xl md:text-3xl font-bold mb-3">
            Together, let's reduce food waste.
          </h2>

          <p className="text-green-100 mb-6 max-w-xl">
            Discover nearby food donations and help provide meals
            to people who need them.
          </p>

          <Link
            to="/ngo/browse"
            className="inline-flex items-center gap-2 bg-white text-[#174c35] px-5 py-3 rounded-xl font-semibold hover:bg-green-50"
          >
            Browse Donations <ArrowRight size={18} />
          </Link>
        </section>

        {/* Statistics */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <div className="flex justify-between items-center mb-4">
              <p className="text-gray-500 text-sm">Available Donations</p>
              <Package className="text-green-700" />
            </div>
            <h3 className="text-3xl font-bold text-[#174c35]">18</h3>
            <p className="text-sm text-gray-400 mt-1">Nearby food listings</p>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <div className="flex justify-between items-center mb-4">
              <p className="text-gray-500 text-sm">Active Requests</p>
              <Clock className="text-orange-500" />
            </div>
            <h3 className="text-3xl font-bold text-[#174c35]">5</h3>
            <p className="text-sm text-gray-400 mt-1">Requests in progress</p>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <div className="flex justify-between items-center mb-4">
              <p className="text-gray-500 text-sm">Meals Received</p>
              <Heart className="text-red-500" />
            </div>
            <h3 className="text-3xl font-bold text-[#174c35]">240</h3>
            <p className="text-sm text-gray-400 mt-1">Meals collected so far</p>
          </div>

        </section>

        {/* Split Allocation Feature */}
        <section className="bg-white border border-green-100 rounded-2xl p-6 md:p-8 mb-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-5">

            <div className="flex items-start gap-4">
              <div className="bg-green-100 p-4 rounded-xl">
                <Users size={28} className="text-green-700" />
              </div>

              <div>
                <h2 className="text-xl font-bold text-[#174c35]">
                  Multiple NGO Food Allocation
                </h2>

                <p className="text-sm text-gray-500 mt-2 max-w-xl">
                  Divide large food donations among multiple NGOs so that
                  more organisations can receive food and help more people.
                </p>
              </div>
            </div>

            <Link
              to="/ngo/split-allocation"
              className="shrink-0 inline-flex items-center justify-center gap-2 bg-[#174c35] text-white px-5 py-3 rounded-xl font-semibold hover:bg-[#236343]"
            >
              Manage Allocation <ArrowRight size={18} />
            </Link>

          </div>
        </section>

        {/* Nearby Donations */}
        <section>
          <div className="flex justify-between items-center mb-5">
            <div>
              <h2 className="text-xl font-bold text-[#174c35]">
                Nearby Donations
              </h2>
              <p className="text-sm text-gray-500 mt-1">
                Food available around your location
              </p>
            </div>

            <Link
              to="/ngo/browse"
              className="text-green-700 font-semibold text-sm flex items-center gap-1"
            >
              View All <ArrowRight size={16} />
            </Link>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-5">
            {donations.map((donation) => (
              <div
                key={donation.id}
                className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100"
              >
                <div className="flex justify-between items-start mb-4">
                  <div className="bg-green-100 p-3 rounded-xl">
                    <Leaf className="text-green-700" size={23} />
                  </div>

                  <span className="bg-green-100 text-green-700 text-xs font-semibold px-3 py-1 rounded-full">
                    Available
                  </span>
                </div>

                <h3 className="text-lg font-bold text-[#174c35]">
                  {donation.name}
                </h3>

                <p className="text-sm text-gray-500 mt-1">
                  {donation.category} Food · {donation.quantity}
                </p>

                <div className="border-t border-gray-100 mt-4 pt-4 space-y-3">
                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <MapPin size={16} /> {donation.location}
                  </p>

                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <Clock size={16} /> {donation.time}
                  </p>

                  <p className="text-xs text-green-700 font-medium">
                    {donation.distance}
                  </p>
                </div>

                <Link
                  to="/ngo/browse"
                  className="mt-5 w-full flex justify-center items-center gap-2 bg-[#174c35] text-white py-3 rounded-xl font-medium hover:bg-[#236343]"
                >
                  View Donation <ArrowRight size={17} />
                </Link>
              </div>
            ))}
          </div>
        </section>

        <p className="text-center text-xs text-gray-400 mt-10">
          ShareBite · Sharing food, spreading kindness.
        </p>

      </main>
    </div>
  )
}

export default NGODashboard
