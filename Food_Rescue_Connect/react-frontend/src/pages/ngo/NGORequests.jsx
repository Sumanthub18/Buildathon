
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  Search,
  Package,
  History,
  Settings,
  LogOut,
  MapPin,
  Clock,
  Calendar,
  XCircle,
} from 'lucide-react'

const requests = [
  {
    id: 1,
    food: 'Vegetable Rice',
    category: 'Veg',
    requested: '15 meals',
    date: 'Today, 11:30 AM',
    location: 'Rajajinagar, Bengaluru',
    status: 'Pending',
    pickup: 'Not assigned',
  },
  {
    id: 2,
    food: 'Chicken Biryani',
    category: 'Non-Veg',
    requested: '10 meals',
    date: 'Today, 10:15 AM',
    location: 'Malleshwaram, Bengaluru',
    status: 'Approved',
    pickup: 'Awaiting volunteer',
  },
  {
    id: 3,
    food: 'Fresh Fruits',
    category: 'Veg',
    requested: '5 kg',
    date: 'Yesterday, 3:00 PM',
    location: 'Vijayanagar, Bengaluru',
    status: 'Completed',
    pickup: 'Delivered',
  },
  {
    id: 4,
    food: 'Chapati and Curry',
    category: 'Veg',
    requested: '10 meals',
    date: 'Yesterday, 1:00 PM',
    location: 'Vijayanagar, Bengaluru',
    status: 'Rejected',
    pickup: 'Not available',
  },
]

function NGORequests() {
  const getStatusStyle = (status) => {
    switch (status) {
      case 'Approved':
        return 'bg-blue-100 text-blue-700'
      case 'Completed':
        return 'bg-green-100 text-green-700'
      case 'Rejected':
        return 'bg-red-100 text-red-700'
      default:
        return 'bg-orange-100 text-orange-700'
    }
  }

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
          <Link to="/ngo" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <LayoutDashboard size={19} /> Dashboard
          </Link>

          <Link to="/ngo/browse" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Search size={19} /> Browse Donations
          </Link>

          <Link to="/ngo/requests" className="flex items-center gap-3 bg-white/15 rounded-xl px-4 py-3">
            <Package size={19} /> My Requests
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

        <header className="mb-8">
          <Link to="/ngo" className="text-sm text-green-700 font-medium">
            ← Back to Dashboard
          </Link>

          <h2 className="text-2xl font-bold text-[#174c35] mt-4">
            My Requests
          </h2>

          <p className="text-gray-500 mt-1">
            Track the food donations requested by your organisation.
          </p>
        </header>

        {/* Statistics */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <p className="text-sm text-gray-500">Total Requests</p>
            <h3 className="text-3xl font-bold text-[#174c35] mt-2">4</h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <p className="text-sm text-gray-500">Pending</p>
            <h3 className="text-3xl font-bold text-orange-500 mt-2">1</h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <p className="text-sm text-gray-500">Approved</p>
            <h3 className="text-3xl font-bold text-blue-600 mt-2">1</h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <p className="text-sm text-gray-500">Completed</p>
            <h3 className="text-3xl font-bold text-green-600 mt-2">1</h3>
          </div>

        </section>

        {/* Request List */}
        <section>
          <h3 className="text-lg font-bold text-[#174c35] mb-5">
            Your Food Requests
          </h3>

          <div className="space-y-5">
            {requests.map((request) => (
              <div
                key={request.id}
                className="bg-white rounded-2xl p-5 md:p-6 shadow-sm border border-gray-100"
              >
                <div className="flex flex-wrap justify-between items-start gap-3">

                  <div>
                    <span className="text-xs bg-green-100 text-green-700 px-3 py-1 rounded-full">
                      {request.category}
                    </span>

                    <h3 className="text-lg font-bold text-[#174c35] mt-3">
                      {request.food}
                    </h3>

                    <p className="text-sm text-gray-500 mt-1">
                      Requested quantity: {request.requested}
                    </p>
                  </div>

                  <span className={`text-xs font-semibold px-3 py-2 rounded-full ${getStatusStyle(request.status)}`}>
                    {request.status}
                  </span>

                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 border-t border-gray-100 mt-5 pt-5">

                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <Calendar size={16} className="text-green-700" />
                    {request.date}
                  </p>

                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <MapPin size={16} className="text-green-700" />
                    {request.location}
                  </p>

                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <Clock size={16} className="text-green-700" />
                    Pickup: {request.pickup}
                  </p>

                </div>

                {request.status === 'Pending' && (
                  <button
                    onClick={() => alert('Cancellation will be connected to the backend later.')}
                    className="mt-5 flex items-center gap-2 text-sm font-semibold text-red-600 hover:text-red-700"
                  >
                    <XCircle size={17} />
                    Cancel Request
                  </button>
                )}

              </div>
            ))}
          </div>
        </section>

      </main>
    </div>
  )
}

export default NGORequests
