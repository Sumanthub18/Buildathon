
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Leaf, User, Mail, Lock, Phone, ArrowRight } from 'lucide-react'

function Signup() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [password, setPassword] = useState('')
  const [role, setRole] = useState('')

  return (
    <div className="min-h-screen bg-[#f8faf7] flex items-center justify-center px-6 py-12">

      <div className="w-full max-w-lg bg-white rounded-3xl shadow-lg p-10">

        <Link to="/" className="flex justify-center items-center gap-2 text-2xl font-bold text-green-800">
          <Leaf />
          ShareBite
        </Link>

        <h2 className="text-3xl font-bold text-center mt-8">
          Create Account
        </h2>

        <p className="text-gray-500 text-center mt-3">
          Join us in reducing food waste and sharing hope.
        </p>

        <form className="mt-8 space-y-5">

          <div>
            <label className="block text-sm font-semibold mb-2">Full Name</label>
            <div className="flex items-center border rounded-xl px-4 py-3 gap-3">
              <User className="text-gray-400" size={20} />
              <input
                type="text"
                placeholder="Enter your name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full outline-none"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold mb-2">Email Address</label>
            <div className="flex items-center border rounded-xl px-4 py-3 gap-3">
              <Mail className="text-gray-400" size={20} />
              <input
                type="email"
                placeholder="Enter your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full outline-none"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold mb-2">Phone Number</label>
            <div className="flex items-center border rounded-xl px-4 py-3 gap-3">
              <Phone className="text-gray-400" size={20} />
              <input
                type="tel"
                placeholder="Enter your phone number"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                className="w-full outline-none"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold mb-2">Password</label>
            <div className="flex items-center border rounded-xl px-4 py-3 gap-3">
              <Lock className="text-gray-400" size={20} />
              <input
                type="password"
                placeholder="Create a password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full outline-none"
                required
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold mb-2">Register As</label>
            <select
              value={role}
              onChange={(e) => setRole(e.target.value)}
              className="w-full border rounded-xl px-4 py-3 outline-none bg-white"
              required
            >
              <option value="">Select your role</option>
              <option value="donor">Donor</option>
              <option value="ngo">NGO</option>
              <option value="volunteer">Volunteer</option>
            </select>
          </div>

          <button
            type="submit"
            className="w-full bg-green-700 text-white py-3 rounded-xl font-semibold hover:bg-green-800 flex justify-center items-center gap-2"
          >
            Create Account <ArrowRight size={18} />
          </button>

        </form>

        <p className="text-center text-gray-500 mt-7">
          Already have an account?{' '}
          <Link to="/login" className="text-green-700 font-semibold">
            Login
          </Link>
        </p>

        <Link to="/" className="block text-center text-sm text-gray-400 mt-5 hover:text-green-700">
          Back to Home
        </Link>

      </div>
    </div>
  )
}

export default Signup

