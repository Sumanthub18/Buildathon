
import { motion } from 'motion/react'
import { Link } from 'react-router-dom'
import {
  Heart,
  Utensils,
  Truck,
  Users,
  ArrowRight,
  Leaf,
} from 'lucide-react'

function Welcome() {
  const roles = [
    { name: 'Donor', icon: <Utensils size={35} />, path: '/signup' },
    { name: 'NGO', icon: <Heart size={35} />, path: '/signup' },
    { name: 'Volunteer', icon: <Truck size={35} />, path: '/signup' },
    { name: 'Admin', icon: <Users size={35} />, path: '/login' },
  ]

  return (
    <div className="min-h-screen bg-[#f8faf7] text-gray-800">

      <nav className="flex items-center justify-between px-8 py-5 bg-white shadow-sm">
        <h1 className="text-2xl font-bold text-green-800">
          <Leaf className="inline mr-2" />
          ShareBite
        </h1>

        <div className="flex gap-8 items-center">
          <a href="#about" className="hover:text-green-700">About</a>
          <a href="#how" className="hover:text-green-700">How it works</a>
          <Link to="/signup" className="bg-green-700 text-white px-5 py-2 rounded-lg hover:bg-green-800">
            Join us
          </Link>
          <Link to="/login" className="text-green-700 font-semibold">
            Login
          </Link>
        </div>
      </nav>

      <section className="max-w-7xl mx-auto px-8 py-28 grid md:grid-cols-2 gap-12 items-center">
        <div>
          <motion.div
            initial={{ opacity: 0, y: 25 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7 }}
          >
            <p className="text-green-700 font-semibold mb-4">
              TOGETHER, WE CAN MAKE A DIFFERENCE
            </p>

            <h2 className="text-5xl md:text-6xl font-bold leading-tight">
              Good Food.
              <span className="text-green-700"> Greater Good.</span>
            </h2>

            <p className="text-gray-600 text-lg mt-6 leading-relaxed">
              Turning surplus food into hope. ShareBite connects food
              donors, NGOs and volunteers to make sure good food reaches
              people who need it.
            </p>

            <Link to="/signup" className="inline-flex items-center gap-2 mt-8 bg-green-700 text-white px-7 py-3 rounded-xl hover:bg-green-800">
              Get Started <ArrowRight size={18} />
            </Link>
          </motion.div>
        </div>

        <div className="bg-green-100 rounded-3xl p-16 text-center">
          <Heart size={110} className="mx-auto text-green-700" />
          <h3 className="text-3xl font-bold mt-6 text-green-900">
            Every Meal Matters
          </h3>
          <p className="text-gray-600 mt-3">
            Share a meal. Share kindness.
          </p>
        </div>
      </section>

      <section id="about" className="bg-white py-20 px-8 text-center">
        <h2 className="text-3xl font-bold text-green-800">
          Why ShareBite?
        </h2>
        <p className="max-w-3xl mx-auto mt-6 text-gray-600 text-lg leading-relaxed">
          Every day, surplus food goes to waste while many people
          struggle to access meals. ShareBite brings donors, NGOs
          and volunteers together to reduce food waste and support
          communities.
        </p>
      </section>

      <section id="how" className="py-20 px-8 text-center">
        <h2 className="text-3xl font-bold text-green-800">
          How It Works
        </h2>

        <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto mt-12">
          {[
            {
              icon: <Utensils size={42} />,
              title: 'Donate Food',
              description: 'List surplus food with quantity and pickup details.',
            },
            {
              icon: <Users size={42} />,
              title: 'Request Food',
              description: 'NGOs discover nearby donations and request meals.',
            },
            {
              icon: <Truck size={42} />,
              title: 'Deliver Food',
              description: 'Volunteers help transport food to those in need.',
            },
          ].map((item) => (
            <div key={item.title} className="bg-white p-10 rounded-2xl shadow-sm">
              <div className="text-green-700 flex justify-center">
                {item.icon}
              </div>
              <h3 className="text-xl font-bold mt-5">{item.title}</h3>
              <p className="text-gray-600 mt-3">{item.description}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="join" className="bg-green-50 py-20 px-8 text-center">
        <h2 className="text-3xl font-bold text-green-900">
          Be Part of the Change
        </h2>

        <p className="text-gray-600 mt-4">
          Choose how you want to contribute.
        </p>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6 max-w-6xl mx-auto mt-12">
          {roles.map((role) => (
            <div key={role.name} className="bg-white p-8 rounded-2xl shadow-sm">
              <div className="text-green-700 flex justify-center">
                {role.icon}
              </div>
              <h3 className="text-xl font-bold mt-4">{role.name}</h3>
              <Link
                to={role.path}
                className="inline-flex items-center gap-2 mt-5 text-green-700 font-semibold hover:text-green-900"
              >
                Continue <ArrowRight size={16} />
              </Link>
            </div>
          ))}
        </div>
      </section>

      <footer className="bg-green-950 text-white text-center py-8">
        <h2 className="text-xl font-bold">ShareBite</h2>
        <p className="text-green-100 mt-2">
          Reducing food waste. Sharing hope.
        </p>
        <p className="text-green-200 text-sm mt-4">
          © 2026 ShareBite. All rights reserved.
        </p>
      </footer>

    </div>
  )
}

export default Welcome
