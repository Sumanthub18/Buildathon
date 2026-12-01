
import {
  LayoutDashboard,
  PlusCircle,
  Package,
  History,
  Bell,
  Settings,
  LogOut,
  Leaf,
  Utensils,
  Clock,
  CheckCircle,
  ArrowRight,
} from 'lucide-react'

import { Link } from 'react-router-dom'

function DonorDashboard() {
  return (
    <div className="min-h-screen bg-[#f8faf7] flex">

      {/* Sidebar */}
      <aside className="w-64 bg-[#174c35] text-white min-h-screen p-6 hidden md:flex flex-col">
        <h1 className="text-2xl font-bold mb-10">ShareBite</h1>

        <nav className="space-y-3">
          <Link to="/donor" className="flex items-center gap-3 p-3 rounded-lg bg-white/15">
            <LayoutDashboard size={20} />
            Dashboard
          </Link>

          <Link to="/donor/add-donation" className="flex items-center gap-3 p-3 rounded-lg hover:bg-white/10">
            <PlusCircle size={20} />
            Add Donation
          </Link>

          <Link to="/donor/my-donations" className="flex items-center gap-3 p-3 rounded-lg hover:bg-white/10">
            <Package size={20} />
            My Donations
          </Link>

          <Link to="/donor/donation-history" className="flex items-center gap-3 p-3 rounded-lg hover:bg-white/10">
            <History size={20} />
            Donation History
          </Link>

          <Link to="/donor/my-donations" className="flex items-center gap-3 p-3 rounded-lg hover:bg-white/10">
            <Settings size={20} />
            Settings
          </Link>
        </nav>

        <div className="mt-auto">
          <Link to="/" className="flex items-center gap-3 p-3 rounded-lg hover:bg-white/10">
            <LogOut size={20} />
            Logout
          </Link>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-5 md:p-10">

        <div className="flex justify-between items-center mb-8">
          <div>
            <h2 className="text-2xl font-bold text-gray-800">
              Donor Dashboard
            </h2>
            <p className="text-gray-500 mt-1">
              Welcome back! Make a difference with every donation.
            </p>
          </div>
          <Bell className="text-gray-600" />
        </div>

        {/* Mobile Navigation */}
        <div className="grid grid-cols-2 gap-3 mb-8 md:hidden">
          <Link to="/donor" className="bg-white p-3 rounded-xl shadow-sm text-center text-sm font-semibold">
            Dashboard
          </Link>
          <Link to="/donor/add-donation" className="bg-white p-3 rounded-xl shadow-sm text-center text-sm font-semibold">
            Add Donation
          </Link>
          <Link to="/donor/my-donations" className="bg-[#174c35] text-white p-3 rounded-xl shadow-sm text-center text-sm font-semibold">
            My Donations
          </Link>
          <Link to="/donor/donation-history" className="bg-white p-3 rounded-xl shadow-sm text-center text-sm font-semibold">
            Donation History
          </Link>
        </div>

        {/* Welcome Banner */}
        <div className="bg-[#e1f1e5] rounded-2xl p-7 mb-8">
          <h3 className="text-2xl font-bold text-[#174c35] mb-2">
            Share food. Spread happiness.
          </h3>
          <p className="text-gray-700 mb-5">
            Your surplus food can make a meaningful difference in someone's life.
          </p>

          <Link
            to="/donor/add-donation"
            className="inline-flex items-center gap-2 bg-[#174c35] text-white px-5 py-3 rounded-lg font-semibold hover:bg-[#236647]"
          >
            <PlusCircle size={18} />
            Add a Donation
          </Link>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">
          <div className="bg-white p-6 rounded-xl shadow-sm">
            <Package className="text-green-700 mb-3" />
            <p className="text-gray-500">Total Donations</p>
            <h3 className="text-3xl font-bold text-gray-800">12</h3>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm">
            <CheckCircle className="text-green-700 mb-3" />
            <p className="text-gray-500">Completed</p>
            <h3 className="text-3xl font-bold text-gray-800">8</h3>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm">
            <Clock className="text-orange-500 mb-3" />
            <p className="text-gray-500">Pending</p>
            <h3 className="text-3xl font-bold text-gray-800">4</h3>
          </div>
        </div>

        {/* My Donations */}
        <div className="bg-white rounded-2xl shadow-sm p-6 mb-8">
          <div className="flex justify-between items-center mb-5">
            <div>
              <h3 className="text-xl font-bold text-gray-800">
                My Donations
              </h3>
              <p className="text-gray-500 text-sm mt-1">
                View and manage all your food donations.
              </p>
            </div>

            <Link
              to="/donor/my-donations"
              className="text-green-800 font-semibold flex items-center gap-2 hover:underline"
            >
              View All <ArrowRight size={18} />
            </Link>
          </div>

          <div className="border border-green-100 bg-green-50 rounded-xl p-5 flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div className="flex items-center gap-3">
              <div className="bg-white p-3 rounded-lg">
                <Utensils className="text-green-700" />
              </div>
              <div>
                <h4 className="font-semibold text-gray-800">
                  Manage Your Donations
                </h4>
                <p className="text-gray-500 text-sm">
                  Check your listed food, requests and donation status.
                </p>
              </div>
            </div>

            <Link
              to="/donor/my-donations"
              className="bg-[#174c35] text-white px-5 py-3 rounded-lg font-semibold hover:bg-[#236647]"
            >
              My Donations
            </Link>
          </div>
        </div>

        {/* Recent Donations */}
        <div className="bg-white rounded-2xl shadow-sm p-6">
          <div className="flex justify-between items-center mb-5">
            <h3 className="text-xl font-bold text-gray-800">
              Recent Donations
            </h3>

            <Link
              to="/donor/my-donations"
              className="text-green-800 font-semibold hover:underline"
            >
              View All
            </Link>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between border-b pb-4">
              <div className="flex items-center gap-3">
                <Leaf className="text-green-700" />
                <div>
                  <p className="font-semibold text-gray-800">Vegetable Rice</p>
                  <p className="text-sm text-gray-500">Yesterday</p>
                </div>
              </div>
              <span className="text-green-700 bg-green-50 px-3 py-1 rounded-full text-sm">
                Completed
              </span>
            </div>

            <div className="flex items-center justify-between border-b pb-4">
              <div className="flex items-center gap-3">
                <Utensils className="text-green-700" />
                <div>
                  <p className="font-semibold text-gray-800">Chapati and Curry</p>
                  <p className="text-sm text-gray-500">2 days ago</p>
                </div>
              </div>
              <span className="text-orange-600 bg-orange-50 px-3 py-1 rounded-full text-sm">
                Pending
              </span>
            </div>
          </div>
        </div>

      </main>
    </div>
  )
}

export default DonorDashboard
