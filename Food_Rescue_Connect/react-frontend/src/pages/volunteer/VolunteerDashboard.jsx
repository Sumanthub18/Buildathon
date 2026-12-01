
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  MapPin,
  Package,
  History,
  Settings,
  LogOut,
  Bell,
  Clock,
  Navigation,
  CheckCircle,
  XCircle,
  Truck,
  Award,
  Heart,
  ArrowRight,
} from 'lucide-react'

const initialTasks = [
  {
    id: 1,
    food: 'Vegetable Rice',
    quantity: '30 meals',
    pickup: 'Rajajinagar, Bengaluru',
    delivery: 'Vijayanagar, Bengaluru',
    distance: '2.5 km away',
    time: 'Pickup by 4:00 PM',
    status: 'Available',
  },
  {
    id: 2,
    food: 'Chapati and Curry',
    quantity: '20 meals',
    pickup: 'Malleshwaram, Bengaluru',
    delivery: 'Yeshwanthpur, Bengaluru',
    distance: '4 km away',
    time: 'Pickup by 5:00 PM',
    status: 'Available',
  },
  {
    id: 3,
    food: 'Fresh Fruits',
    quantity: '10 kg',
    pickup: 'Vijayanagar, Bengaluru',
    delivery: 'Rajajinagar, Bengaluru',
    distance: '3 km away',
    time: 'Pickup by 6:00 PM',
    status: 'Available',
  },
]

function VolunteerDashboard() {
  const [tasks, setTasks] = useState(initialTasks)
  const [message, setMessage] = useState('')

  const acceptTask = (id) => {
    setTasks((previousTasks) =>
      previousTasks.map((task) =>
        task.id === id
          ? { ...task, status: 'Accepted' }
          : task
      )
    )

    setMessage('Task accepted successfully!')
  }

  const rejectTask = (id) => {
    setTasks((previousTasks) =>
      previousTasks.filter((task) => task.id !== id)
    )

    setMessage('Task removed from your available list.')
  }

  const availableTasks = tasks.filter(
    (task) => task.status === 'Available'
  )

  const acceptedTasks = tasks.filter(
    (task) => task.status === 'Accepted'
  )

  return (
    <div className="min-h-screen bg-[#f8faf7] flex">

      {/* Sidebar */}
      <aside className="hidden md:flex w-64 bg-[#174c35] text-white flex-col p-6">

        <h1 className="text-2xl font-bold mb-10">
          ShareBite<span className="text-green-300">.</span>
        </h1>

        <p className="text-xs uppercase tracking-wider text-green-200 mb-4">
          Volunteer Menu
        </p>

        <nav className="space-y-2">

          <Link
            to="/volunteer"
            className="flex items-center gap-3 bg-white/15 rounded-xl px-4 py-3"
          >
            <LayoutDashboard size={19} />
            Dashboard
          </Link>

          <Link
            to="/volunteer/tasks"
            className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3"
          >
            <Package size={19} />
            My Tasks
          </Link>

          <Link
            to="/volunteer/history"
            className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3"
          >
            <History size={19} />
            Task History
          </Link>

          <Link
            to="/volunteer/settings"
            className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3"
          >
            <Settings size={19} />
            Settings
          </Link>

        </nav>

        <Link
          to="/"
          className="flex items-center gap-3 mt-auto hover:bg-white/10 rounded-xl px-4 py-3"
        >
          <LogOut size={19} />
          Logout
        </Link>

      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-5 md:p-8">

        {/* Header */}
        <header className="flex justify-between items-center mb-8">

          <div>
            <p className="text-sm text-gray-500">
              Volunteer Portal
            </p>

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
            Welcome, Volunteer!
          </p>

          <h2 className="text-2xl md:text-3xl font-bold mb-3">
            Be someone's reason to smile today.
          </h2>

          <p className="text-green-100 mb-6 max-w-xl">
            Help transport surplus food from donors to NGOs
            and make sure good food reaches people in need.
          </p>

          <a
            href="#available-tasks"
            className="inline-flex items-center gap-2 bg-white text-[#174c35] px-5 py-3 rounded-xl font-semibold hover:bg-green-50"
          >
            Find Delivery Tasks
            <ArrowRight size={18} />
          </a>

        </section>

        {/* Statistics */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <Package className="text-green-700 mb-3" size={23} />

            <p className="text-sm text-gray-500">
              Available Tasks
            </p>

            <h3 className="text-3xl font-bold text-[#174c35] mt-1">
              {availableTasks.length}
            </h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <Truck className="text-blue-600 mb-3" size={23} />

            <p className="text-sm text-gray-500">
              Accepted Tasks
            </p>

            <h3 className="text-3xl font-bold text-[#174c35] mt-1">
              {acceptedTasks.length}
            </h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <Award className="text-orange-500 mb-3" size={23} />

            <p className="text-sm text-gray-500">
              Volunteer Points
            </p>

            <h3 className="text-3xl font-bold text-[#174c35] mt-1">
              120
            </h3>

            <p className="text-xs text-gray-400 mt-1">
              Sample demonstration points
            </p>
          </div>

        </section>

        {/* Accepted Tasks */}
        {acceptedTasks.length > 0 && (
          <section className="mb-8">

            <h2 className="text-xl font-bold text-[#174c35] mb-4">
              Your Accepted Tasks
            </h2>

            {acceptedTasks.map((task) => (
              <div
                key={task.id}
                className="bg-green-50 border border-green-200 rounded-2xl p-5 mb-3"
              >
                <div className="flex flex-wrap justify-between gap-3">

                  <div>
                    <h3 className="font-bold text-[#174c35]">
                      {task.food}
                    </h3>

                    <p className="text-sm text-gray-600 mt-1">
                      {task.quantity}
                    </p>
                  </div>

                  <span className="bg-green-100 text-green-700 text-xs font-semibold px-3 py-2 rounded-full h-fit">
                    Accepted
                  </span>

                </div>

                <Link
                  to="/volunteer/tasks"
                  className="inline-flex items-center gap-2 text-green-800 font-semibold text-sm mt-4"
                >
                  Continue Task <ArrowRight size={16} />
                </Link>

              </div>
            ))}

          </section>
        )}

        {/* Available Tasks */}
        <section id="available-tasks">

          <div className="flex justify-between items-center mb-5">

            <div>
              <h2 className="text-xl font-bold text-[#174c35]">
                Available Delivery Tasks
              </h2>

              <p className="text-sm text-gray-500 mt-1">
                Help collect and deliver nearby food donations.
              </p>
            </div>

            <span className="text-sm text-green-700 font-semibold">
              {availableTasks.length} Available
            </span>

          </div>

          {message && (
            <div className="bg-green-50 text-green-800 p-3 rounded-xl mb-5 text-sm">
              {message}
            </div>
          )}

          {availableTasks.length > 0 ? (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">

              {availableTasks.map((task) => (
                <div
                  key={task.id}
                  className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100"
                >

                  <div className="flex justify-between items-start mb-4">

                    <div className="bg-green-100 p-3 rounded-xl">
                      <Truck size={23} className="text-green-700" />
                    </div>

                    <span className="bg-green-100 text-green-700 text-xs font-semibold px-3 py-1 rounded-full">
                      Available
                    </span>

                  </div>

                  <h3 className="text-lg font-bold text-[#174c35]">
                    {task.food}
                  </h3>

                  <p className="text-sm text-gray-500 mt-1">
                    {task.quantity}
                  </p>

                  <div className="border-t border-gray-100 mt-4 pt-4 space-y-3">

                    <p className="flex items-center gap-2 text-sm text-gray-600">
                      <MapPin size={16} className="text-green-700" />
                      Pickup: {task.pickup}
                    </p>

                    <p className="flex items-center gap-2 text-sm text-gray-600">
                      <Navigation size={16} className="text-blue-600" />
                      Delivery: {task.delivery}
                    </p>

                    <p className="flex items-center gap-2 text-sm text-gray-600">
                      <Clock size={16} />
                      {task.time}
                    </p>

                    <p className="text-xs text-green-700 font-semibold">
                      {task.distance}
                    </p>

                  </div>

                  <div className="grid grid-cols-2 gap-3 mt-5">

                    <button
                      onClick={() => acceptTask(task.id)}
                      className="flex justify-center items-center gap-2 bg-[#174c35] text-white py-3 rounded-xl font-semibold hover:bg-[#236343]"
                    >
                      <CheckCircle size={17} />
                      Accept
                    </button>

                    <button
                      onClick={() => rejectTask(task.id)}
                      className="flex justify-center items-center gap-2 border border-red-200 text-red-600 py-3 rounded-xl font-semibold hover:bg-red-50"
                    >
                      <XCircle size={17} />
                      Reject
                    </button>

                  </div>

                </div>
              ))}

            </div>
          ) : (
            <div className="bg-white rounded-2xl p-10 text-center">
              <Heart size={35} className="mx-auto text-green-600 mb-3" />

              <h3 className="font-bold text-[#174c35]">
                No available tasks
              </h3>

              <p className="text-sm text-gray-500 mt-2">
                You've reviewed all the available tasks.
              </p>
            </div>
          )}

        </section>

        <p className="text-center text-xs text-gray-400 mt-10">
          ShareBite · Every delivery makes a difference.
        </p>

      </main>

    </div>
  )
}

export default VolunteerDashboard
