
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Settings,
  LogOut,
  MapPin,
  Clock,
  Package,
  CheckCircle,
  XCircle,
  Truck,
  Navigation,
  Phone,
} from 'lucide-react'

const initialTasks = [
  {
    id: 1,
    food: 'Vegetable Rice',
    ngo: 'Helping Hands NGO',
    quantity: '20 meals',
    pickup: 'Rajajinagar',
    delivery: 'Malleshwaram',
    distance: '3.2 km',
    time: '12:30 PM',
  },
  {
    id: 2,
    food: 'Chapati and Curry',
    ngo: 'Care Foundation',
    quantity: '15 meals',
    pickup: 'Vijayanagar',
    delivery: 'Basaveshwaranagar',
    distance: '4.5 km',
    time: '1:00 PM',
  },
  {
    id: 3,
    food: 'Fresh Fruits',
    ngo: 'Hope Society',
    quantity: '10 kg',
    pickup: 'Malleshwaram',
    delivery: 'Yeshwanthpur',
    distance: '2.8 km',
    time: '2:00 PM',
  },
]

function VolunteerTasks() {
  const [tasks, setTasks] = useState(initialTasks)
  const [acceptedTasks, setAcceptedTasks] = useState([])
  const [activeTab, setActiveTab] = useState('available')

  const acceptTask = (task) => {
    setTasks(tasks.filter((item) => item.id !== task.id))
    setAcceptedTasks([...acceptedTasks, task])
  }

  const rejectTask = (id) => {
    setTasks(tasks.filter((task) => task.id !== id))
  }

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

          <Link to="/volunteer/tasks" className="flex items-center gap-3 p-3 rounded-xl bg-white/15">
            <ClipboardList size={20} />
            My Tasks
          </Link>

          <Link to="/volunteer/history" className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/10">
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

        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
          <div>
            <p className="text-gray-500 text-sm">Volunteer Portal / My Tasks</p>
            <h2 className="text-3xl font-bold text-gray-800 mt-1">My Tasks</h2>
            <p className="text-gray-500 mt-2">
              Manage your food pickup and delivery tasks.
            </p>
          </div>

          <div className="bg-white rounded-xl px-5 py-3 shadow-sm">
            <p className="text-sm text-gray-500">Accepted Tasks</p>
            <p className="text-2xl font-bold text-[#1c7549]">
              {acceptedTasks.length}
            </p>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-3 mb-7">
          <button
            onClick={() => setActiveTab('available')}
            className={`px-5 py-3 rounded-xl font-medium ${
              activeTab === 'available'
                ? 'bg-[#1c7549] text-white'
                : 'bg-white text-gray-600 border'
            }`}
          >
            Available Tasks ({tasks.length})
          </button>

          <button
            onClick={() => setActiveTab('accepted')}
            className={`px-5 py-3 rounded-xl font-medium ${
              activeTab === 'accepted'
                ? 'bg-[#1c7549] text-white'
                : 'bg-white text-gray-600 border'
            }`}
          >
            Accepted ({acceptedTasks.length})
          </button>
        </div>

        {/* Available Tasks */}
        {activeTab === 'available' && (
          <div className="space-y-5">
            {tasks.length === 0 ? (
              <div className="bg-white rounded-2xl p-10 text-center">
                <Package size={40} className="mx-auto text-gray-400 mb-3" />
                <h3 className="text-lg font-semibold text-gray-700">
                  No available tasks
                </h3>
                <p className="text-gray-500 mt-2">
                  Check back later for new delivery opportunities.
                </p>
              </div>
            ) : (
              tasks.map((task) => (
                <div key={task.id} className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
                  <div className="flex flex-col sm:flex-row sm:justify-between gap-4">
                    <div>
                      <span className="text-xs font-semibold bg-green-100 text-green-700 px-3 py-1 rounded-full">
                        Available
                      </span>

                      <h3 className="text-xl font-bold text-gray-800 mt-3">
                        {task.food}
                      </h3>

                      <p className="text-gray-500 text-sm mt-1">
                        Requested by {task.ngo}
                      </p>
                    </div>

                    <div className="text-left sm:text-right">
                      <p className="text-[#1c7549] font-bold text-lg">
                        {task.quantity}
                      </p>
                      <p className="text-gray-500 text-sm">Food quantity</p>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-6">
                    <div className="flex gap-3 items-start">
                      <MapPin className="text-[#1c7549] mt-1" size={19} />
                      <div>
                        <p className="text-xs text-gray-400">Pickup Location</p>
                        <p className="text-gray-700 font-medium">{task.pickup}</p>
                      </div>
                    </div>

                    <div className="flex gap-3 items-start">
                      <Navigation className="text-[#1c7549] mt-1" size={19} />
                      <div>
                        <p className="text-xs text-gray-400">Delivery Location</p>
                        <p className="text-gray-700 font-medium">{task.delivery}</p>
                      </div>
                    </div>

                    <div className="flex gap-3 items-start">
                      <Clock className="text-[#1c7549] mt-1" size={19} />
                      <div>
                        <p className="text-xs text-gray-400">Pickup Time</p>
                        <p className="text-gray-700 font-medium">{task.time}</p>
                      </div>
                    </div>

                    <div className="flex gap-3 items-start">
                      <Truck className="text-[#1c7549] mt-1" size={19} />
                      <div>
                        <p className="text-xs text-gray-400">Travel Distance</p>
                        <p className="text-gray-700 font-medium">{task.distance}</p>
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-col sm:flex-row gap-3 mt-6">
                    <button
                      onClick={() => acceptTask(task)}
                      className="flex-1 flex justify-center items-center gap-2 bg-[#1c7549] text-white py-3 rounded-xl hover:bg-[#155c39] transition"
                    >
                      <CheckCircle size={18} />
                      Accept Task
                    </button>

                    <button
                      onClick={() => rejectTask(task.id)}
                      className="flex-1 flex justify-center items-center gap-2 border border-red-200 text-red-600 py-3 rounded-xl hover:bg-red-50 transition"
                    >
                      <XCircle size={18} />
                      Reject
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* Accepted Tasks */}
        {activeTab === 'accepted' && (
          <div className="space-y-5">
            {acceptedTasks.length === 0 ? (
              <div className="bg-white rounded-2xl p-10 text-center">
                <ClipboardList size={40} className="mx-auto text-gray-400 mb-3" />
                <h3 className="text-lg font-semibold text-gray-700">
                  No accepted tasks yet
                </h3>
                <p className="text-gray-500 mt-2">
                  Accept an available task to see it here.
                </p>
              </div>
            ) : (
              acceptedTasks.map((task) => (
                <div key={task.id} className="bg-white rounded-2xl p-6 shadow-sm border border-green-100">
                  <span className="text-xs font-semibold bg-blue-100 text-blue-700 px-3 py-1 rounded-full">
                    Accepted
                  </span>

                  <h3 className="text-xl font-bold text-gray-800 mt-3">
                    {task.food}
                  </h3>

                  <p className="text-gray-500 text-sm mt-1">
                    {task.quantity} · {task.ngo}
                  </p>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-5 text-sm">
                    <p className="text-gray-600">
                      <MapPin size={16} className="inline mr-2 text-[#1c7549]" />
                      Pickup: {task.pickup}
                    </p>
                    <p className="text-gray-600">
                      <Navigation size={16} className="inline mr-2 text-[#1c7549]" />
                      Delivery: {task.delivery}
                    </p>
                    <p className="text-gray-600">
                      <Clock size={16} className="inline mr-2 text-[#1c7549]" />
                      {task.time}
                    </p>
                    <p className="text-gray-600">
                      <Truck size={16} className="inline mr-2 text-[#1c7549]" />
                      {task.distance}
                    </p>
                  </div>

                  <div className="mt-5 p-4 bg-green-50 rounded-xl">
                    <p className="text-sm text-green-800 font-medium">
                      Your task has been accepted!
                    </p>
                    <p className="text-xs text-green-700 mt-1">
                      Pickup and delivery verification will be available in the next step.
                    </p>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

      </main>
    </div>
  )
}

export default VolunteerTasks
