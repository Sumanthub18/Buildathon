
import { Link } from 'react-router-dom'
import {
  Leaf,
  ArrowLeft,
  PlusCircle,
  Package,
  Clock,
  CheckCircle,
  Eye,
  MapPin,
  CalendarDays,
} from 'lucide-react'

const donations = [
  {
    id: 1,
    name: 'Vegetable Rice',
    category: 'Vegetarian',
    quantity: '20 Meals',
    date: '01 Dec 2026',
    location: 'Bangalore',
    status: 'Completed',
  },
  {
    id: 2,
    name: 'Chapati and Curry',
    category: 'Vegetarian',
    quantity: '15 Meals',
    date: '01 Dec 2026',
    location: 'Bangalore',
    status: 'Pending',
  },
  {
    id: 3,
    name: 'Fresh Fruits',
    category: 'Vegetarian',
    quantity: '10 kg',
    date: '30 Nov 2026',
    location: 'Bangalore',
    status: 'Approved',
  },
  {
    id: 4,
    name: 'Chicken Biryani',
    category: 'Non-Vegetarian',
    quantity: '25 Meals',
    date: '29 Nov 2026',
    location: 'Bangalore',
    status: 'Requested',
  },
]

function MyDonations() {
  const getStatusStyle = (status) => {
    switch (status) {
      case 'Completed':
        return 'bg-green-100 text-green-700'
      case 'Pending':
        return 'bg-orange-100 text-orange-700'
      case 'Approved':
        return 'bg-blue-100 text-blue-700'
      case 'Requested':
        return 'bg-purple-100 text-purple-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  return (
    <div className="min-h-screen bg-[#f8faf7]">

      {/* Header */}
      <header className="bg-white shadow-sm px-6 md:px-10 py-5">
        <div className="max-w-7xl mx-auto flex justify-between items-center">

          <Link to="/donor" className="text-2xl font-bold text-green-800 flex items-center gap-2">
            <Leaf /> ShareBite
          </Link>

          <Link to="/donor" className="text-green-700 font-semibold">
            Dashboard
          </Link>

        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-10">

        {/* Page Heading */}
        <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-5 mb-10">

          <div>
            <Link to="/donor" className="flex items-center gap-2 text-green-700 mb-4">
              <ArrowLeft size={18} /> Back to Dashboard
            </Link>

            <h1 className="text-3xl font-bold text-gray-800">
              My Donations
            </h1>

            <p className="text-gray-500 mt-2">
              Manage and track all your food donations.
            </p>
          </div>

          <Link
            to="/donor/add-donation"
            className="inline-flex items-center justify-center gap-2 bg-green-700 text-white px-6 py-3 rounded-xl hover:bg-green-800 font-semibold"
          >
            <PlusCircle size={20} />
            Add Donation
          </Link>

        </div>

        {/* Statistics */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-5 mb-10">

          <div className="bg-white rounded-2xl p-5 shadow-sm">
            <Package className="text-green-700" size={28} />
            <p className="text-gray-500 mt-3">Total Donations</p>
            <h2 className="text-3xl font-bold mt-1">04</h2>
          </div>

          <div className="bg-white rounded-2xl p-5 shadow-sm">
            <Clock className="text-orange-500" size={28} />
            <p className="text-gray-500 mt-3">Pending</p>
            <h2 className="text-3xl font-bold mt-1">01</h2>
          </div>

          <div className="bg-white rounded-2xl p-5 shadow-sm">
            <Eye className="text-blue-600" size={28} />
            <p className="text-gray-500 mt-3">Approved</p>
            <h2 className="text-3xl font-bold mt-1">01</h2>
          </div>

          <div className="bg-white rounded-2xl p-5 shadow-sm">
            <CheckCircle className="text-green-700" size={28} />
            <p className="text-gray-500 mt-3">Completed</p>
            <h2 className="text-3xl font-bold mt-1">01</h2>
          </div>

        </section>

        {/* Donation List */}
        <section className="bg-white rounded-2xl shadow-sm p-6">

          <div className="flex justify-between items-center mb-6">
            <h2 className="text-xl font-bold text-gray-800">
              All Food Listings
            </h2>

            <span className="text-sm text-gray-500">
              4 donations
            </span>
          </div>

          <div className="space-y-5">

            {donations.map((donation) => (

              <div
                key={donation.id}
                className="border rounded-2xl p-5 hover:shadow-sm transition"
              >

                <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-4">

                  <div>
                    <h3 className="text-lg font-bold text-gray-800">
                      {donation.name}
                    </h3>

                    <p className="text-sm text-gray-500 mt-1">
                      {donation.category} · {donation.quantity}
                    </p>

                    <div className="flex flex-wrap gap-4 mt-3 text-sm text-gray-500">

                      <span className="flex items-center gap-1">
                        <CalendarDays size={15} />
                        {donation.date}
                      </span>

                      <span className="flex items-center gap-1">
                        <MapPin size={15} />
                        {donation.location}
                      </span>

                    </div>
                  </div>

                  <div className="flex items-center gap-3">

                    <span className={`px-4 py-2 rounded-full text-sm font-semibold ${getStatusStyle(donation.status)}`}>
                      {donation.status}
                    </span>

                  </div>

                </div>

              </div>

            ))}

          </div>

        </section>

        {/* Information */}
        <div className="bg-green-50 rounded-2xl p-5 mt-8">
          <p className="text-green-900 text-sm">
            <strong>Note:</strong> Donation information and statuses shown here
            are sample data. They will be connected to the backend later.
          </p>
        </div>

      </main>

    </div>
  )
}

export default MyDonations
