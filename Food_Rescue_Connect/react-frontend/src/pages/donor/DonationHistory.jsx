
import { Link } from 'react-router-dom'
import {
  ArrowLeft,
  History,
  CheckCircle,
  XCircle,
  Clock,
  Leaf,
  Utensils,
} from 'lucide-react'

const history = [
  {
    name: 'Vegetable Rice',
    date: 'November 28, 2026',
    quantity: '25 meals',
    status: 'Completed',
    icon: Leaf,
  },
  {
    name: 'Chapati and Curry',
    date: 'November 25, 2026',
    quantity: '15 meals',
    status: 'Completed',
    icon: Utensils,
  },
  {
    name: 'Fresh Fruits',
    date: 'November 20, 2026',
    quantity: '5 kg',
    status: 'Cancelled',
    icon: Leaf,
  },
  {
    name: 'Chicken Biryani',
    date: 'November 15, 2026',
    quantity: '20 meals',
    status: 'Expired',
    icon: Utensils,
  },
]

function DonationHistory() {
  return (
    <div className="min-h-screen bg-[#f8faf7] p-5 md:p-10">
      <div className="max-w-5xl mx-auto">

        <Link
          to="/donor"
          className="inline-flex items-center gap-2 text-green-800 mb-6 font-medium"
        >
          <ArrowLeft size={18} />
          Back to Dashboard
        </Link>

        <div className="mb-8">
          <div className="flex items-center gap-3 mb-2">
            <History className="text-green-800" size={30} />
            <h1 className="text-3xl font-bold text-gray-800">
              Donation History
            </h1>
          </div>
          <p className="text-gray-500">
            Keep track of your completed and past food donations.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
          <div className="bg-white rounded-xl p-5 shadow-sm">
            <CheckCircle className="text-green-700 mb-2" />
            <p className="text-gray-500 text-sm">Completed</p>
            <h2 className="text-2xl font-bold">2</h2>
          </div>

          <div className="bg-white rounded-xl p-5 shadow-sm">
            <XCircle className="text-red-500 mb-2" />
            <p className="text-gray-500 text-sm">Cancelled</p>
            <h2 className="text-2xl font-bold">1</h2>
          </div>

          <div className="bg-white rounded-xl p-5 shadow-sm">
            <Clock className="text-orange-500 mb-2" />
            <p className="text-gray-500 text-sm">Expired</p>
            <h2 className="text-2xl font-bold">1</h2>
          </div>
        </div>

        <div className="bg-white rounded-2xl shadow-sm p-6">
          <h2 className="text-xl font-bold text-gray-800 mb-5">
            Past Donations
          </h2>

          <div className="space-y-4">
            {history.map((item, index) => {
              const Icon = item.icon

              return (
                <div
                  key={index}
                  className="border border-gray-100 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                >
                  <div className="flex items-center gap-4">
                    <div className="bg-green-50 p-3 rounded-lg">
                      <Icon className="text-green-700" size={22} />
                    </div>

                    <div>
                      <h3 className="font-semibold text-gray-800">
                        {item.name}
                      </h3>
                      <p className="text-sm text-gray-500">
                        {item.date} · {item.quantity}
                      </p>
                    </div>
                  </div>

                  <span
                    className={`px-4 py-2 rounded-full text-sm font-medium w-fit ${
                      item.status === 'Completed'
                        ? 'bg-green-50 text-green-700'
                        : item.status === 'Cancelled'
                        ? 'bg-red-50 text-red-600'
                        : 'bg-orange-50 text-orange-600'
                    }`}
                  >
                    {item.status}
                  </span>
                </div>
              )
            })}
          </div>
        </div>

      </div>
    </div>
  )
}

export default DonationHistory
