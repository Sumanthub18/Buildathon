
import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  LayoutDashboard,
  Search,
  Package,
  History,
  Settings,
  LogOut,
  MapPin,
  Clock,
  Leaf,
  Utensils,
  Filter,
  ArrowRight,
  Navigation,
  LocateFixed,
  Users,
} from 'lucide-react'

const donations = [
  { id: 1, name: 'Vegetable Rice', category: 'Veg', quantity: '30 meals', location: 'Rajajinagar, Bengaluru', distance: '2.5 km away', time: 'Prepared 1 hour ago', expiry: 'Safe to consume until 6:00 PM', lat: 13.0108, lng: 77.5511 },
  { id: 2, name: 'Chapati and Curry', category: 'Veg', quantity: '20 meals', location: 'Vijayanagar, Bengaluru', distance: '4 km away', time: 'Prepared 2 hours ago', expiry: 'Safe to consume until 7:00 PM', lat: 12.9700, lng: 77.5380 },
  { id: 3, name: 'Chicken Biryani', category: 'Non-Veg', quantity: '25 meals', location: 'Malleshwaram, Bengaluru', distance: '5 km away', time: 'Prepared 30 minutes ago', expiry: 'Safe to consume until 5:30 PM', lat: 13.0031, lng: 77.5643 },
  { id: 4, name: 'Fresh Fruits', category: 'Veg', quantity: '10 kg', location: 'Vijayanagar, Bengaluru', distance: '3 km away', time: 'Prepared 3 hours ago', expiry: 'Safe to consume until tomorrow', lat: 12.9700, lng: 77.5380 },
  { id: 5, name: 'Paneer Fried Rice', category: 'Veg', quantity: '15 meals', location: 'Rajajinagar, Bengaluru', distance: '2 km away', time: 'Prepared 45 minutes ago', expiry: 'Safe to consume until 8:00 PM', lat: 13.0108, lng: 77.5511 },
  { id: 6, name: 'Egg Rice', category: 'Non-Veg', quantity: '20 meals', location: 'Malleshwaram, Bengaluru', distance: '4.5 km away', time: 'Prepared 1 hour ago', expiry: 'Safe to consume until 6:30 PM', lat: 13.0031, lng: 77.5643 },
]

const manualLocations = {
  'Rajajinagar': { lat: 13.0108, lng: 77.5511 },
  'Vijayanagar': { lat: 12.9700, lng: 77.5380 },
  'Malleshwaram': { lat: 13.0031, lng: 77.5643 },
  'Majestic': { lat: 12.9767, lng: 77.5713 },
  'Jayanagar': { lat: 12.9250, lng: 77.5838 },
  'Yeshwanthpur': { lat: 13.0285, lng: 77.5400 },
}

function calculateDistance(lat1, lng1, lat2, lng2) {
  const toRadians = (value) => (value * Math.PI) / 180

  const earthRadius = 6371

  const latDifference = toRadians(lat2 - lat1)
  const lngDifference = toRadians(lng2 - lng1)

  const a =
    Math.sin(latDifference / 2) ** 2 +
    Math.cos(toRadians(lat1)) *
      Math.cos(toRadians(lat2)) *
      Math.sin(lngDifference / 2) ** 2

  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))

  return earthRadius * c
}

function BrowseDonations() {
  const [category, setCategory] = useState('All')
  const [search, setSearch] = useState('')
  const [userLocation, setUserLocation] = useState(null)
  const [locationLabel, setLocationLabel] = useState('')
  const [manualArea, setManualArea] = useState('')
  const [locationMessage, setLocationMessage] = useState('')
  const [loadingLocation, setLoadingLocation] = useState(false)

  const getCurrentLocation = () => {
    setLocationMessage('')

    if (!navigator.geolocation) {
      setLocationMessage('GPS is not supported by this browser. Please select your location manually.')
      return
    }

    setLoadingLocation(true)

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const coordinates = {
          lat: position.coords.latitude,
          lng: position.coords.longitude,
        }

        setUserLocation(coordinates)
        setLocationLabel('Your current GPS location')
        setManualArea('')
        setLocationMessage('Your current location was detected successfully.')
        setLoadingLocation(false)
      },
      (error) => {
        let message = 'Unable to detect your location.'

        if (error.code === error.PERMISSION_DENIED) {
          message = 'Location permission was denied. Please select your area manually.'
        } else if (error.code === error.POSITION_UNAVAILABLE) {
          message = 'Your location is currently unavailable. Try manual location selection.'
        } else if (error.code === error.TIMEOUT) {
          message = 'Location request timed out. Please try again.'
        }

        setLocationMessage(message)
        setLoadingLocation(false)
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0,
      }
    )
  }

  const handleManualLocation = (area) => {
    setManualArea(area)
    setLocationMessage('')

    if (!area) {
      setUserLocation(null)
      setLocationLabel('')
      return
    }

    setUserLocation(manualLocations[area])
    setLocationLabel(`${area}, Bengaluru (manual location)`)
    setLocationMessage(`Location set to ${area}. Distances are calculated from this area.`)
  }

  const filteredDonations = donations
    .map((donation) => {
      if (!userLocation) {
        return {
          ...donation,
          calculatedDistance: null,
          displayedDistance: donation.distance,
        }
      }

      const distance = calculateDistance(
        userLocation.lat,
        userLocation.lng,
        donation.lat,
        donation.lng
      )

      return {
        ...donation,
        calculatedDistance: distance,
        displayedDistance:
          distance < 1
            ? `${Math.round(distance * 1000)} m away`
            : `${distance.toFixed(1)} km away`,
      }
    })
    .filter((donation) => {
      const matchesCategory =
        category === 'All' || donation.category === category

      const matchesSearch =
        donation.name.toLowerCase().includes(search.toLowerCase()) ||
        donation.location.toLowerCase().includes(search.toLowerCase())

      return matchesCategory && matchesSearch
    })
    .sort((a, b) => {
      if (a.calculatedDistance === null || b.calculatedDistance === null) {
        return 0
      }

      return a.calculatedDistance - b.calculatedDistance
    })

  return (
    <div className="min-h-screen bg-[#f8faf7] flex">

      {/* Sidebar */}
      <aside className="hidden md:flex w-64 bg-[#174c35] text-white flex-col p-6">
        <h1 className="text-2xl font-bold mb-10">
          ShareBite<span className="text-green-300">.</span>
        </h1>

        <p className="text-xs uppercase tracking-wider text-green-200 mb-4">
          NGO Menu
        </p>

        <nav className="space-y-2">
          <Link to="/ngo" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <LayoutDashboard size={19} /> Dashboard
          </Link>

          <Link to="/ngo/browse" className="flex items-center gap-3 bg-white/15 rounded-xl px-4 py-3">
            <Search size={19} /> Browse Donations
          </Link>

          <Link to="/ngo/requests" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Package size={19} /> My Requests
          </Link>

          <Link to="/ngo/split-allocation" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Users size={19} /> Split Allocation
          </Link>

          <Link to="/ngo/history" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <History size={19} /> Request History
          </Link>

          <Link to="/ngo/settings" className="flex items-center gap-3 hover:bg-white/10 rounded-xl px-4 py-3">
            <Settings size={19} /> Settings
          </Link>
        </nav>

        <Link to="/" className="flex items-center gap-3 mt-auto hover:bg-white/10 rounded-xl px-4 py-3">
          <LogOut size={19} /> Logout
        </Link>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-5 md:p-8">

        <header className="mb-8">
          <Link to="/ngo" className="text-sm text-green-700 font-medium">
            ← Back to Dashboard
          </Link>

          <h2 className="text-2xl font-bold text-[#174c35] mt-4">
            Browse Donations
          </h2>

          <p className="text-gray-500 mt-1">
            Find available food donations near your location.
          </p>
        </header>

        {/* Location Tracking */}
        <section className="bg-white rounded-2xl p-5 shadow-sm mb-6">

          <div className="flex items-center gap-3 mb-4">
            <div className="bg-green-100 p-3 rounded-xl">
              <MapPin className="text-green-700" size={23} />
            </div>

            <div>
              <h3 className="font-bold text-[#174c35]">
                Your Location
              </h3>

              <p className="text-sm text-gray-500">
                Find food donations closest to you.
              </p>
            </div>
          </div>

          <button
            onClick={getCurrentLocation}
            disabled={loadingLocation}
            className="w-full sm:w-auto flex items-center justify-center gap-2 bg-[#174c35] text-white px-5 py-3 rounded-xl font-semibold hover:bg-[#236343] disabled:bg-gray-400"
          >
            <LocateFixed size={19} />
            {loadingLocation ? 'Detecting Location...' : 'Use My Current Location'}
          </button>

          <div className="mt-5">
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Or select your location manually
            </label>

            <select
              value={manualArea}
              onChange={(e) => handleManualLocation(e.target.value)}
              className="w-full sm:max-w-md border border-gray-200 rounded-xl p-3 outline-none focus:border-green-600 bg-white"
            >
              <option value="">Select your area</option>
              {Object.keys(manualLocations).map((area) => (
                <option key={area} value={area}>
                  {area}, Bengaluru
                </option>
              ))}
            </select>
          </div>

          {locationLabel && (
            <div className="mt-4 flex items-center gap-2 text-sm text-green-700 bg-green-50 p-3 rounded-xl">
              <Navigation size={17} />
              <span>{locationLabel}</span>
            </div>
          )}

          {locationMessage && (
            <p className="text-sm text-gray-600 mt-3">
              {locationMessage}
            </p>
          )}

          <p className="text-xs text-gray-400 mt-3">
            Allow location permission in your browser when using GPS.
            Manual locations use approximate area coordinates.
          </p>

        </section>

        {/* Search */}
        <div className="bg-white rounded-2xl p-4 shadow-sm mb-5 flex items-center gap-3">
          <Search className="text-gray-400" size={21} />

          <input
            type="text"
            placeholder="Search food or location..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full outline-none text-gray-700"
          />
        </div>

        {/* Category Filters */}
        <div className="flex flex-wrap items-center gap-3 mb-7">
          <div className="flex items-center gap-2 text-gray-500 text-sm">
            <Filter size={17} />
            Filter:
          </div>

          {['All', 'Veg', 'Non-Veg'].map((item) => (
            <button
              key={item}
              onClick={() => setCategory(item)}
              className={`px-5 py-2 rounded-full text-sm font-semibold ${
                category === item
                  ? 'bg-[#174c35] text-white'
                  : 'bg-white text-gray-600 border border-gray-200'
              }`}
            >
              {item}
            </button>
          ))}
        </div>

        {/* Donation Results */}
        <div className="flex justify-between items-center mb-5">
          <div>
            <h3 className="text-lg font-bold text-[#174c35]">
              Available Food
            </h3>

            {userLocation && (
              <p className="text-xs text-green-700 mt-1">
                Sorted by nearest location
              </p>
            )}
          </div>

          <p className="text-sm text-gray-500">
            {filteredDonations.length} donations found
          </p>
        </div>

        {filteredDonations.length > 0 ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-5">
            {filteredDonations.map((donation) => (
              <div
                key={donation.id}
                className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100"
              >
                <div className="flex justify-between items-center mb-4">
                  <div className="bg-green-100 p-3 rounded-xl">
                    {donation.category === 'Veg' ? (
                      <Leaf className="text-green-700" size={23} />
                    ) : (
                      <Utensils className="text-orange-600" size={23} />
                    )}
                  </div>

                  <span className={`text-xs font-semibold px-3 py-1 rounded-full ${
                    donation.category === 'Veg'
                      ? 'bg-green-100 text-green-700'
                      : 'bg-orange-100 text-orange-700'
                  }`}>
                    {donation.category}
                  </span>
                </div>

                <h3 className="text-lg font-bold text-[#174c35]">
                  {donation.name}
                </h3>

                <p className="text-sm text-gray-500 mt-1">
                  Quantity: {donation.quantity}
                </p>

                <div className="border-t border-gray-100 mt-4 pt-4 space-y-3">
                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <MapPin size={16} />
                    {donation.location}
                  </p>

                  <p className="flex items-center gap-2 text-xs text-green-700 font-semibold">
                    <Navigation size={15} />
                    {donation.displayedDistance}
                  </p>

                  <p className="flex items-center gap-2 text-sm text-gray-600">
                    <Clock size={16} />
                    {donation.time}
                  </p>
                </div>

                <div className="bg-green-50 rounded-xl p-3 mt-4">
                  <p className="text-xs text-green-800">
                    {donation.expiry}
                  </p>
                </div>

                <Link
                  to={`/ngo/donation/${donation.id}`}
                  className="mt-5 w-full flex justify-center items-center gap-2 bg-[#174c35] text-white py-3 rounded-xl font-medium hover:bg-[#236343]"
                >
                  View Details <ArrowRight size={17} />
                </Link>
              </div>
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-2xl p-10 text-center">
            <Search size={35} className="mx-auto text-gray-300 mb-3" />
            <h3 className="font-bold text-[#174c35]">
              No donations found
            </h3>
            <p className="text-sm text-gray-500 mt-2">
              Try another search or category.
            </p>
          </div>
        )}

      </main>
    </div>
  )
}

export default BrowseDonations
