
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  ArrowLeft,
  Package,
  Users,
  Plus,
  Trash2,
  CheckCircle,
  MapPin,
  Utensils,
} from 'lucide-react'

const initialAllocations = [
  { id: 1, ngo: 'Helping Hands NGO', quantity: 40 },
  { id: 2, ngo: 'Food for All Foundation', quantity: 35 },
]

function SplitAllocation() {
  const totalQuantity = 100

  const [allocations, setAllocations] = useState(initialAllocations)
  const [ngoName, setNgoName] = useState('')
  const [quantity, setQuantity] = useState('')
  const [message, setMessage] = useState('')

  const allocatedQuantity = allocations.reduce(
    (total, item) => total + item.quantity,
    0
  )

  const remainingQuantity = totalQuantity - allocatedQuantity

  const handleAllocation = (e) => {
    e.preventDefault()
    setMessage('')

    const requestedQuantity = Number(quantity)

    if (!ngoName.trim()) {
      setMessage('Please enter the NGO name.')
      return
    }

    if (!Number.isInteger(requestedQuantity) || requestedQuantity <= 0) {
      setMessage('Please enter a valid whole number of meals.')
      return
    }

    if (requestedQuantity > remainingQuantity) {
      setMessage(`Only ${remainingQuantity} meals are remaining.`)
      return
    }

    setAllocations([
      ...allocations,
      {
        id: Date.now(),
        ngo: ngoName.trim(),
        quantity: requestedQuantity,
      },
    ])

    setNgoName('')
    setQuantity('')
    setMessage('Allocation added successfully!')
  }

  const removeAllocation = (id) => {
    setAllocations(
      allocations.filter((item) => item.id !== id)
    )
    setMessage('Allocation removed. Quantity restored.')
  }

  return (
    <div className="min-h-screen bg-[#f8faf7] p-5 md:p-10">

      <div className="max-w-5xl mx-auto">

        <Link
          to="/ngo"
          className="inline-flex items-center gap-2 text-green-700 font-medium mb-7"
        >
          <ArrowLeft size={18} />
          Back to Dashboard
        </Link>

        {/* Header */}
        <div className="mb-8">
          <p className="text-sm text-green-700 font-semibold">
            SHAREBITE FOOD DISTRIBUTION
          </p>

          <h1 className="text-3xl font-bold text-[#174c35] mt-2">
            Multiple NGO Allocation
          </h1>

          <p className="text-gray-500 mt-2">
            Distribute one food donation among multiple NGOs.
          </p>
        </div>

        {/* Donation Information */}
        <div className="bg-[#174c35] text-white rounded-2xl p-6 md:p-8 mb-6">

          <div className="flex items-center gap-3 mb-5">
            <div className="bg-white/15 p-3 rounded-xl">
              <Utensils size={25} />
            </div>

            <div>
              <h2 className="text-xl font-bold">Vegetable Rice</h2>
              <p className="text-green-200 text-sm">
                Sample food donation
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-5">
            <div>
              <p className="text-green-200 text-sm">Total Quantity</p>
              <h3 className="text-3xl font-bold mt-1">
                {totalQuantity}
              </h3>
              <p className="text-green-200 text-sm">Meals</p>
            </div>

            <div>
              <p className="text-green-200 text-sm">Pickup Location</p>
              <p className="font-semibold mt-2 flex items-center gap-2">
                <MapPin size={17} />
                Rajajinagar, Bengaluru
              </p>
            </div>
          </div>

        </div>

        {/* Quantity Overview */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-6">

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <Package className="text-green-700 mb-3" size={23} />
            <p className="text-sm text-gray-500">Total Meals</p>
            <h3 className="text-2xl font-bold text-[#174c35]">
              {totalQuantity}
            </h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <Users className="text-blue-600 mb-3" size={23} />
            <p className="text-sm text-gray-500">Allocated Meals</p>
            <h3 className="text-2xl font-bold text-blue-600">
              {allocatedQuantity}
            </h3>
          </div>

          <div className="bg-white p-5 rounded-2xl shadow-sm">
            <Package className="text-orange-500 mb-3" size={23} />
            <p className="text-sm text-gray-500">Remaining Meals</p>
            <h3 className="text-2xl font-bold text-orange-500">
              {remainingQuantity}
            </h3>
          </div>

        </div>

        {/* Allocation Progress */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-6">

          <div className="flex justify-between items-center mb-3">
            <h2 className="font-bold text-[#174c35]">
              Allocation Progress
            </h2>

            <span className="text-sm text-green-700 font-semibold">
              {allocatedQuantity}% allocated
            </span>
          </div>

          <div className="w-full bg-gray-100 rounded-full h-4 overflow-hidden">
            <div
              className="bg-green-600 h-4 rounded-full transition-all duration-300"
              style={{
                width: `${(allocatedQuantity / totalQuantity) * 100}%`,
              }}
            />
          </div>

          <p className="text-xs text-gray-500 mt-3">
            {remainingQuantity === 0
              ? 'All meals have been allocated.'
              : `${remainingQuantity} meals are still available for allocation.`}
          </p>

        </div>

        {/* Existing Allocations */}
        <div className="bg-white rounded-2xl p-6 shadow-sm mb-6">

          <h2 className="text-xl font-bold text-[#174c35] mb-5">
            NGO Allocations
          </h2>

          {allocations.length === 0 ? (
            <p className="text-gray-500 text-sm">
              No NGOs have been allocated food yet.
            </p>
          ) : (
            <div className="space-y-4">
              {allocations.map((item) => (
                <div
                  key={item.id}
                  className="flex flex-wrap justify-between items-center gap-3 border border-gray-100 rounded-xl p-4"
                >
                  <div className="flex items-center gap-3">
                    <div className="bg-green-100 p-3 rounded-xl">
                      <Users size={20} className="text-green-700" />
                    </div>

                    <div>
                      <h3 className="font-semibold text-[#174c35]">
                        {item.ngo}
                      </h3>
                      <p className="text-sm text-gray-500">
                        Allocated quantity
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-4">
                    <span className="font-bold text-green-700">
                      {item.quantity} meals
                    </span>

                    <button
                      onClick={() => removeAllocation(item.id)}
                      title="Remove allocation"
                      className="p-2 text-red-500 hover:bg-red-50 rounded-lg"
                    >
                      <Trash2 size={18} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

        </div>

        {/* Add Allocation */}
        <div className="bg-white rounded-2xl p-6 shadow-sm">

          <h2 className="text-xl font-bold text-[#174c35] mb-2">
            Add NGO Allocation
          </h2>

          <p className="text-sm text-gray-500 mb-6">
            Assign a portion of the remaining food to another NGO.
          </p>

          <form onSubmit={handleAllocation}>

            <div className="mb-5">
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                NGO Name
              </label>

              <input
                type="text"
                value={ngoName}
                onChange={(e) => setNgoName(e.target.value)}
                placeholder="Enter NGO name"
                className="w-full border border-gray-200 rounded-xl p-3 outline-none focus:border-green-600"
              />
            </div>

            <div className="mb-5">
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Number of Meals
              </label>

              <input
                type="number"
                min="1"
                max={remainingQuantity}
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                placeholder={`Maximum ${remainingQuantity} meals`}
                className="w-full border border-gray-200 rounded-xl p-3 outline-none focus:border-green-600"
              />
            </div>

            {message && (
              <div className="mb-5 bg-green-50 text-green-800 p-3 rounded-xl text-sm">
                {message}
              </div>
            )}

            <button
              type="submit"
              disabled={remainingQuantity === 0}
              className="w-full bg-[#174c35] text-white py-3 rounded-xl font-semibold flex justify-center items-center gap-2 hover:bg-[#236343] disabled:bg-gray-400"
            >
              <Plus size={19} />
              Add Allocation
            </button>

          </form>

        </div>

        {remainingQuantity === 0 && (
          <div className="mt-6 bg-green-50 border border-green-200 rounded-2xl p-5 flex items-center gap-3">
            <CheckCircle className="text-green-700 shrink-0" size={24} />
            <div>
              <h3 className="font-bold text-green-800">
                Donation Fully Allocated!
              </h3>
              <p className="text-sm text-green-700">
                All 100 meals have been distributed among the NGOs.
              </p>
            </div>
          </div>
        )}

      </div>
    </div>
  )
}

export default SplitAllocation
