
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  ClipboardList,
  History,
  Settings,
  LogOut,
  Award,
  Star,
  Trophy,
  Heart,
  Package,
  Target,
  Gift,
  CheckCircle,
} from 'lucide-react'

const badges = [
  {
    title: 'First Delivery',
    description: 'Complete your first food delivery.',
    icon: Package,
    unlocked: true,
    color: 'bg-green-100 text-green-700',
  },
  {
    title: 'Helping Hand',
    description: 'Complete 5 successful deliveries.',
    icon: Heart,
    unlocked: true,
    color: 'bg-pink-100 text-pink-700',
  },
  {
    title: 'Food Hero',
    description: 'Complete 10 successful deliveries.',
    icon: Star,
    unlocked: false,
    color: 'bg-yellow-100 text-yellow-700',
  },
  {
    title: 'Community Champion',
    description: 'Complete 25 successful deliveries.',
    icon: Trophy,
    unlocked: false,
    color: 'bg-purple-100 text-purple-700',
  },
]

function VolunteerRewards() {
  const totalPoints = 120
  const completedDeliveries = 6
  const nextMilestone = 150
  const progress = Math.min((totalPoints / nextMilestone) * 100, 100)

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

          <Link to="/volunteer/history" className="flex items-center gap-3 p-3 rounded-xl hover:bg-white/10">
            <History size={20} />
            Task History
          </Link>

          <Link to="/volunteer/rewards" className="flex items-center gap-3 p-3 rounded-xl bg-white/15">
            <Award size={20} />
            Rewards & Badges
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
          <p className="text-gray-500 text-sm">Volunteer Portal / Rewards</p>
          <h2 className="text-3xl font-bold text-gray-800 mt-1">
            Rewards & Achievements
          </h2>
          <p className="text-gray-500 mt-2">
            Every delivery makes a difference. Keep earning rewards!
          </p>
        </div>

        {/* Points Banner */}
        <div className="bg-gradient-to-r from-[#155c39] to-[#27965d] rounded-2xl p-7 md:p-10 text-white mb-8">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div>
              <p className="text-green-100">Your Total Reward Points</p>
              <div className="flex items-center gap-3 mt-2">
                <Star size={36} />
                <h3 className="text-5xl font-bold">{totalPoints}</h3>
              </div>
              <p className="text-green-100 text-sm mt-3">
                Thank you for helping reduce food waste!
              </p>
            </div>

            <div className="bg-white/15 rounded-2xl p-5 min-w-48">
              <Trophy size={30} className="mb-3" />
              <p className="text-sm text-green-100">Completed Deliveries</p>
              <p className="text-3xl font-bold mt-1">{completedDeliveries}</p>
            </div>
          </div>
        </div>

        {/* Progress to Next Reward */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-8">
          <div className="flex items-center gap-3 mb-4">
            <Target className="text-green-700" size={24} />
            <h3 className="text-xl font-bold text-gray-800">Next Reward Goal</h3>
          </div>

          <div className="flex justify-between text-sm mb-2">
            <span className="text-gray-600">Progress towards 150 points</span>
            <span className="font-bold text-green-700">{totalPoints}/{nextMilestone}</span>
          </div>

          <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden">
            <div
              className="bg-green-600 h-3 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>

          <p className="text-sm text-gray-500 mt-3">
            Earn {nextMilestone - totalPoints} more points to reach your next milestone!
          </p>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">
          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <Award className="text-green-700 mb-3" size={25} />
            <p className="text-sm text-gray-500">Badges Unlocked</p>
            <h3 className="text-3xl font-bold text-gray-800 mt-1">2 / 4</h3>
          </div>

          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <Package className="text-blue-600 mb-3" size={25} />
            <p className="text-sm text-gray-500">Food Deliveries</p>
            <h3 className="text-3xl font-bold text-gray-800 mt-1">{completedDeliveries}</h3>
          </div>

          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <Gift className="text-purple-600 mb-3" size={25} />
            <p className="text-sm text-gray-500">Next Reward</p>
            <h3 className="text-2xl font-bold text-gray-800 mt-1">150 Points</h3>
          </div>
        </div>

        {/* Badges */}
        <div className="bg-white rounded-2xl p-6 shadow-sm">
          <div className="flex items-center gap-3 mb-6">
            <Trophy className="text-yellow-500" size={25} />
            <h3 className="text-xl font-bold text-gray-800">Achievement Badges</h3>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            {badges.map((badge) => {
              const Icon = badge.icon

              return (
                <div
                  key={badge.title}
                  className={`border rounded-2xl p-5 flex items-center gap-4 ${
                    badge.unlocked ? 'border-green-200 bg-green-50/40' : 'border-gray-200 bg-gray-50'
                  }`}
                >
                  <div className={`p-4 rounded-xl ${badge.color}`}>
                    <Icon size={30} />
                  </div>

                  <div className="flex-1">
                    <h4 className="font-bold text-gray-800">{badge.title}</h4>
                    <p className="text-sm text-gray-500 mt-1">{badge.description}</p>

                    <div className="mt-3">
                      {badge.unlocked ? (
                        <span className="text-xs font-semibold text-green-700 flex items-center gap-1">
                          <CheckCircle size={14} /> Unlocked
                        </span>
                      ) : (
                        <span className="text-xs font-semibold text-gray-400">
                          Not unlocked yet
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        <p className="text-xs text-gray-400 mt-6">
          Demo rewards only. In the final application, points and badges will be
          calculated from backend-confirmed completed deliveries.
        </p>

      </main>
    </div>
  )
}

export default VolunteerRewards
