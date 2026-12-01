
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Leaf, ArrowLeft, Upload, MapPin } from 'lucide-react'

function AddDonation() {
  const [foodType, setFoodType] = useState('')

  return (
    <div className="min-h-screen bg-[#f8faf7] py-10 px-6">

      <div className="max-w-4xl mx-auto">

        <Link to="/donor" className="flex items-center gap-2 text-green-700 font-semibold mb-8">
          <ArrowLeft size={20} /> Back to Dashboard
        </Link>

        <div className="bg-white rounded-3xl shadow-sm p-8 md:p-10">

          <div className="flex items-center gap-3 mb-3">
            <Leaf className="text-green-700" size={32} />
            <h1 className="text-3xl font-bold text-gray-800">
              Add New Donation
            </h1>
          </div>

          <p className="text-gray-500 mb-8">
            Share your surplus food with people who need it.
          </p>

          <form className="space-y-7">

            {/* Food Details */}
            <section>
              <h2 className="text-xl font-bold text-green-800 mb-5">
                Food Details
              </h2>

              <div className="grid md:grid-cols-2 gap-5">

                <div>
                  <label className="block font-semibold mb-2">Food Name *</label>
                  <input type="text" placeholder="e.g. Vegetable Rice"
                    className="w-full border rounded-xl p-3 outline-green-700" required />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Food Category *</label>
                  <select value={foodType} onChange={(e) => setFoodType(e.target.value)}
                    className="w-full border rounded-xl p-3 bg-white" required>
                    <option value="">Select category</option>
                    <option value="veg">Vegetarian</option>
                    <option value="non-veg">Non-Vegetarian</option>
                  </select>
                </div>

                <div>
                  <label className="block font-semibold mb-2">Quantity *</label>
                  <input type="number" min="1" placeholder="Enter quantity"
                    className="w-full border rounded-xl p-3" required />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Quantity Unit *</label>
                  <select className="w-full border rounded-xl p-3 bg-white" required>
                    <option value="">Select unit</option>
                    <option value="meals">Meals</option>
                    <option value="kg">Kilograms (kg)</option>
                    <option value="litres">Litres</option>
                    <option value="packets">Packets</option>
                  </select>
                </div>

                <div>
                  <label className="block font-semibold mb-2">Estimated Number of Meals</label>
                  <input type="number" min="1" placeholder="e.g. 25"
                    className="w-full border rounded-xl p-3" />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Ingredients *</label>
                  <input type="text" placeholder="List the main ingredients"
                    className="w-full border rounded-xl p-3" required />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Allergens</label>
                  <input type="text" placeholder="e.g. Milk, nuts, gluten or None"
                    className="w-full border rounded-xl p-3" />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Food Image</label>
                  <div className="border-2 border-dashed rounded-xl p-4 text-center">
                    <Upload className="mx-auto text-green-700 mb-2" />
                    <input type="file" accept="image/*" className="w-full text-sm" />
                  </div>
                </div>

              </div>
            </section>

            <hr />

            {/* Preparation and Safety */}
            <section>
              <h2 className="text-xl font-bold text-green-800 mb-5">
                Preparation & Food Safety
              </h2>

              <div className="grid md:grid-cols-2 gap-5">

                <div>
                  <label className="block font-semibold mb-2">Preparation Date *</label>
                  <input type="date" className="w-full border rounded-xl p-3" required />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Preparation Time *</label>
                  <input type="time" className="w-full border rounded-xl p-3" required />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Safe-Consumption Deadline *</label>
                  <input type="datetime-local" className="w-full border rounded-xl p-3" required />
                </div>

                <div>
                  <label className="block font-semibold mb-2">Storage Conditions *</label>
                  <select className="w-full border rounded-xl p-3 bg-white" required>
                    <option value="">Select storage condition</option>
                    <option value="room">Room Temperature</option>
                    <option value="refrigerated">Refrigerated</option>
                    <option value="frozen">Frozen</option>
                    <option value="hot">Kept Hot</option>
                  </select>
                </div>

              </div>
            </section>

            <hr />

            {/* Pickup Details */}
            <section>
              <h2 className="text-xl font-bold text-green-800 mb-5">
                Pickup Details
              </h2>

              <div className="space-y-5">

                <div>
                  <label className="block font-semibold mb-2">Pickup Location *</label>
                  <div className="flex gap-2">
                    <input type="text" placeholder="Enter full pickup address"
                      className="w-full border rounded-xl p-3" required />
                    <button type="button" className="bg-green-100 text-green-800 px-4 rounded-xl">
                      <MapPin size={22} />
                    </button>
                  </div>
                  <p className="text-xs text-gray-500 mt-2">
                    Location selection can be connected to GPS later.
                  </p>
                </div>

                <div className="grid md:grid-cols-2 gap-5">
                  <div>
                    <label className="block font-semibold mb-2">Pickup Date *</label>
                    <input type="date" className="w-full border rounded-xl p-3" required />
                  </div>

                  <div>
                    <label className="block font-semibold mb-2">Pickup Time *</label>
                    <input type="time" className="w-full border rounded-xl p-3" required />
                  </div>
                </div>

              </div>
            </section>

            <div className="bg-green-50 p-4 rounded-xl text-sm text-green-900">
              Please provide accurate food preparation, storage and
              consumption information. Do not list food if its safety
              cannot be established.
            </div>

            <button type="submit"
              className="w-full bg-green-700 text-white py-4 rounded-xl font-semibold hover:bg-green-800">
              Submit Donation
            </button>

          </form>

        </div>
      </div>
    </div>
  )
}

export default AddDonation
