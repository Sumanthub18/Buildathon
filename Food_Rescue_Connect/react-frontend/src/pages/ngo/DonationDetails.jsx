
import { Link, useParams } from 'react-router-dom'
import {
  ArrowLeft,
  MapPin,
  Clock,
  Leaf,
  Utensils,
  Package,
  Calendar,
  AlertTriangle,
  Thermometer,
  Heart,
} from 'lucide-react'

const donations = [
  {
    id: 1,
    name: 'Vegetable Rice',
    category: 'Veg',
    quantity: '30 meals',
    location: 'Rajajinagar, Bengaluru',
    distance: '2.5 km away',
    prepared: 'Today, 11:00 AM',
    expiry: 'Today, 6:00 PM',
    ingredients: 'Rice, Carrot, Beans, Peas, Onion and Spices',
    allergens: 'May contain traces of nuts',
    storage: 'Stored in covered food containers',
    pickup: 'Today, 4:00 PM - 5:30 PM',
    description: 'Freshly prepared vegetable rice, packed hygienically and ready for collection.',
  },
  {
    id: 2,
    name: 'Chapati and Curry',
    category: 'Veg',
    quantity: '20 meals',
    location: 'Vijayanagar, Bengaluru',
    distance: '4 km away',
    prepared: 'Today, 10:00 AM',
    expiry: 'Today, 7:00 PM',
    ingredients: 'Wheat flour, Potato, Tomato, Onion and Spices',
    allergens: 'Contains gluten',
    storage: 'Stored in covered food containers',
    pickup: 'Today, 4:30 PM - 6:00 PM',
    description: 'A meal package containing fresh chapatis and vegetable curry.',
  },
  {
    id: 3,
    name: 'Chicken Biryani',
    category: 'Non-Veg',
    quantity: '25 meals',
    location: 'Malleshwaram, Bengaluru',
    distance: '5 km away',
    prepared: 'Today, 11:30 AM',
    expiry: 'Today, 5:30 PM',
    ingredients: 'Rice, Chicken, Onion, Yogurt and Spices',
    allergens: 'Contains dairy',
    storage: 'Stored in insulated food containers',
    pickup: 'Today, 3:00 PM - 4:30 PM',
    description: 'Freshly prepared chicken biryani available for donation pickup.',
  },
  {
    id: 4,
    name: 'Fresh Fruits',
    category: 'Veg',
    quantity: '10 kg',
    location: 'Vijayanagar, Bengaluru',
    distance: '3 km away',
    prepared: 'Today, 9:00 AM',
    expiry: 'Tomorrow, 12:00 PM',
    ingredients: 'Apples, Bananas, Oranges and Grapes',
    allergens: 'No known allergens reported',
    storage: 'Stored in clean crates',
    pickup: 'Today, 4:00 PM - 6:00 PM',
    description: 'A collection of fresh seasonal fruits available for distribution.',
  },
  {
    id: 5,
    name: 'Paneer Fried Rice',
    category: 'Veg',
    quantity: '15 meals',
    location: 'Rajajinagar, Bengaluru',
    distance: '2 km away',
    prepared: 'Today, 11:15 AM',
    expiry: 'Today, 8:00 PM',
    ingredients: 'Rice, Paneer, Carrot, Beans and Spices',
    allergens: 'Contains dairy',
    storage: 'Stored in covered food containers',
    pickup: 'Today, 5:00 PM - 6:30 PM',
    description: 'Freshly prepared paneer fried rice packed for collection.',
  },
  {
    id: 6,
    name: 'Egg Rice',
    category: 'Non-Veg',
    quantity: '20 meals',
    location: 'Malleshwaram, Bengaluru',
    distance: '4.5 km away',
    prepared: 'Today, 11:00 AM',
    expiry: 'Today, 6:30 PM',
    ingredients: 'Rice, Egg, Onion, Carrot and Spices',
    allergens: 'Contains egg',
    storage: 'Stored in covered food containers',
    pickup: 'Today, 4:30 PM - 5:30 PM',
    description: 'Freshly prepared egg rice available for collection.',
  },
]

function DonationDetails() {
  const { id } = useParams()

  const donation = donations.find(
    (item) => item.id === Number(id)
  )

  if (!donation) {
    return (
      <div className="min-h-screen bg-[#f8faf7] flex items-center justify-center p-6">
        <div className="bg-white p-8 rounded-2xl text-center shadow-sm">
          <h2 className="text-xl font-bold text-[#174c35]">
            Donation not found
          </h2>
          <Link to="/ngo/browse" className="text-green-700 mt-4 inline-block">
            Back to Browse Donations
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-[#f8faf7] p-5 md:p-10">

      <div className="max-w-5xl mx-auto">

        <Link
          to="/ngo/browse"
          className="inline-flex items-center gap-2 text-green-700 font-medium mb-7"
        >
          <ArrowLeft size={18} /> Back to Donations
        </Link>

        {/* Title */}
        <div className="bg-[#174c35] text-white rounded-2xl p-7 md:p-9 mb-6">
          <div className="flex justify-between items-start gap-4">
            <div>
              <span className="text-xs bg-white/15 px-3 py-1 rounded-full">
                {donation.category} Food
              </span>

              <h1 className="text-3xl font-bold mt-4">
                {donation.name}
              </h1>

              <p className="text-green-100 mt-2">
                {donation.description}
              </p>
            </div>

            {donation.category === 'Veg' ? (
              <Leaf size={32} className="text-green-300 shrink-0" />
            ) : (
              <Utensils size={32} className="text-orange-300 shrink-0" />
            )}
          </div>
        </div>

        {/* Quantity and Location */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-5 mb-6">

          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <Package className="text-green-700 mb-3" size={25} />
            <p className="text-sm text-gray-500">Available Quantity</p>
            <h2 className="text-2xl font-bold text-[#174c35] mt-1">
              {donation.quantity}
            </h2>
          </div>

          <div className="bg-white rounded-2xl p-6 shadow-sm">
            <MapPin className="text-green-700 mb-3" size={25} />
            <p className="text-sm text-gray-500">Pickup Location</p>
            <h2 className="text-lg font-bold text-[#174c35] mt-1">
              {donation.location}
            </h2>
            <p className="text-sm text-green-700 mt-1">
              {donation.distance}
            </p>
          </div>

        </div>

        {/* Food Information */}
        <div className="bg-white rounded-2xl p-6 md:p-8 shadow-sm mb-6">
          <h2 className="text-xl font-bold text-[#174c35] mb-6">
            Food Information
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">

            <div>
              <p className="text-sm text-gray-500 mb-2">Ingredients</p>
              <p className="text-gray-800">{donation.ingredients}</p>
            </div>

            <div>
              <p className="text-sm text-gray-500 mb-2">Allergens</p>
              <p className="text-gray-800 flex items-center gap-2">
                <AlertTriangle size={17} className="text-orange-500" />
                {donation.allergens}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500 mb-2">Storage Conditions</p>
              <p className="text-gray-800 flex items-center gap-2">
                <Thermometer size={17} className="text-green-700" />
                {donation.storage}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500 mb-2">Preparation Time</p>
              <p className="text-gray-800 flex items-center gap-2">
                <Clock size={17} className="text-green-700" />
                {donation.prepared}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500 mb-2">
                Safe-Consumption Deadline
              </p>
              <p className="text-gray-800 flex items-center gap-2">
                <Calendar size={17} className="text-green-700" />
                {donation.expiry}
              </p>
            </div>

            <div>
              <p className="text-sm text-gray-500 mb-2">Pickup Availability</p>
              <p className="text-gray-800 flex items-center gap-2">
                <Clock size={17} className="text-green-700" />
                {donation.pickup}
              </p>
            </div>

          </div>
        </div>

        {/* Request Section */}
        <div className="bg-white rounded-2xl p-6 md:p-8 shadow-sm">
          <div className="flex items-start gap-3 mb-5">
            <Heart className="text-red-500 mt-1" size={23} />
            <div>
              <h2 className="text-xl font-bold text-[#174c35]">
                Interested in this donation?
              </h2>
              <p className="text-sm text-gray-500 mt-1">
                Submit a request to the donor for the available food.
              </p>
            </div>
          </div>

          <button
            onClick={() => alert('Food request functionality will be connected to the backend next.')}
            className="w-full bg-[#174c35] text-white py-3 rounded-xl font-semibold hover:bg-[#236343]"
          >
            Request Food
          </button>

          <p className="text-xs text-gray-400 text-center mt-3">
            Your request is not confirmed until the donor approves it.
          </p>
        </div>

      </div>
    </div>
  )
}

export default DonationDetails
