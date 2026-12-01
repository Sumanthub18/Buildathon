
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Leaf, Mail, Lock, ArrowRight } from 'lucide-react'

function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  return (
    <div className="min-h-screen bg-[#f8faf7] flex items-center justify-center px-6 py-12">

      <div className="w-full max-w-md bg-white rounded-3xl shadow-lg p-10">

        <Link to="/" className="flex justify-center items-center gap-2 text-2xl font-bold text-green-800">
          <Leaf />
          ShareBite
        </Link>

        <h2 className="text-3xl font-bold text-center mt-10">
          Welcome Back!
        </h2>

        <p className="text-gray-500 text-center mt-3">
          Log in to continue making a difference.
        </p>

        <form className="mt-8 space-y-6">

          <div>
            <label className="block text-sm font-semibold mb-2">
              Email Address
            </label>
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
            <label className="block text-sm font-semibold mb-2">
              Password
            </label>
            <div className="flex items-center border rounded-xl px-4 py-3 gap-3">
              <Lock className="text-gray-400" size={20} />
              <input
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full outline-none"
                required
              />
            </div>
          </div>

          <button
            type="submit"
            className="w-full bg-green-700 text-white py-3 rounded-xl font-semibold hover:bg-green-800 flex justify-center items-center gap-2"
          >
            Login <ArrowRight size={18} />
          </button>

        </form>

        <p className="text-center text-gray-500 mt-8">
          Don't have an account?{' '}
          <Link to="/signup" className="text-green-700 font-semibold">
            Sign up
          </Link>
        </p>

        <Link to="/" className="block text-center text-sm text-gray-400 mt-6 hover:text-green-700">
          Back to Home
        </Link>

      </div>
    </div>
  )
}

export default Login
