
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Settings,
  LogOut,
  CheckCircle,
  XCircle,
  MapPin,
  Calendar,
  Package,
  Award,
} from 'lucide-react'

const history = [
  {
    id: 1,
    food: 'Vegetable Rice',
    ngo: 'Helping Hands NGO',
    quantity: '20 meals',
    location: 'Rajajinagar',
    date: '28 Nov 2026',
    status: 'Completed',
    points: 20,
  },
  {
    id: 2,
    food: 'Chapati and Curry',
    ngo: 'Care Foundation',
    quantity: '15 meals',
    location: 'Vijayanagar',
    date: '25 Nov 2026',
    status: 'Completed',
    points: 15,
  },
  {
    id: 3,
    food: 'Fresh Fruits',
    ngo: 'Hope Society',
    quantity: '10 kg',
    location: 'Malleshwaram',
    date: '22 Nov 2026',
    status: 'Rejected',
    points: 0,
  },
]

function VolunteerHistory() {
  const completed = history.filter((task) => task.status === 'Completed').length
  const rejected = history.filter((task) => task.status === 'Rejected').length
  const totalPoints = history.reduce((sum, task) => sum + task.points, 0)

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

          <Link to="/volunteer/tasks" className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/10">
            <ClipboardList size={20} />
            My Tasks
          </Link>

          <Link to="/volunteer/history" className="flex items-center gap-3 p-3 rounded-xl bg-white/15">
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
          <p className="text-gray-500 text-sm">Volunteer Portal / Task History</p>
          <h2 className="text-3xl font-bold text-gray-800 mt-1">Task History</h2>
          <p className="text-gray-500 mt-2">
            Keep track of your previous delivery activities.
          </p>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">

          <div className="bg-white p-6 rounded-2xl shadow-sm">
            <div className="flex justify-between">
              <p className="text-gray-500">Completed Tasks</p>
              <CheckCircle className="text-green-600" />
            </div>
            <h3 className="text-3xl font-bold text-gray-800 mt-3">{completed}</h3>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-sm">
            <div className="flex justify-between">
              <p className="text-gray-500">Rejected Tasks</p>
              <XCircle className="text-red-500" />
            </div>
            <h3 className="text-3xl font-bold text-gray-800 mt-3">{rejected}</h3>
          </div>

          <div className="bg-white p-6 rounded-2xl shadow-sm">
            <div className="flex justify-between">
              <p className="text-gray-500">Points Earned</p>
              <Award className="text-yellow-500" />
            </div>
            <h3 className="text-3xl font-bold text-gray-800 mt-3">{totalPoints}</h3>
          </div>

        </div>

        {/* History List */}
        <div className="bg-white rounded-2xl shadow-sm p-6">
          <div className="flex items-center gap-2 mb-6">
            <History className="text-[#1c7549]" />
            <h3 className="text-xl font-bold text-gray-800">Previous Activities</h3>
          </div>

          <div className="space-y-5">
            {history.map((task) => (
              <div
                key={task.id}
                className="border border-gray-100 rounded-xl p-5 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-5"
              >
                <div>
                  <div className="flex items-center gap-3 flex-wrap">
                    <h4 className="text-lg font-bold text-gray-800">{task.food}</h4>

                    <span
                      className={`text-xs font-semibold px-3 py-1 rounded-full ${
                        task.status === 'Completed'
                          ? 'bg-green-100 text-green-700'
                          : 'bg-red-100 text-red-600'
                      }`}
                    >
                      {task.status}
                    </span>
                  </div>

                  <p className="text-sm text-gray-500 mt-2">{task.ngo}</p>

                  <div className="flex flex-wrap gap-4 mt-4 text-sm text-gray-500">
                    <span className="flex items-center gap-2">
                      <Package size={16} /> {task.quantity}
                    </span>

                    <span className="flex items-center gap-2">
                      <MapPin size={16} /> {task.location}
                    </span>

                    <span className="flex items-center gap-2">
                      <Calendar size={16} /> {task.date}
                    </span>
                  </div>
                </div>

                <div className="bg-green-50 rounded-xl p-4 min-w-32">
                  <p className="text-xs text-gray-500">Points Earned</p>
                  <p className="text-xl font-bold text-green-700 mt-1">
                    {task.points} pts
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

      </main>
    </div>
  )
}

export default VolunteerHistory
