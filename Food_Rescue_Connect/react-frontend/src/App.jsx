
import { BrowserRouter, Routes, Route } from 'react-router-dom'

// Common
import Welcome from './pages/common/Welcome'

// Authentication
import Login from './pages/auth/Login'
import Signup from './pages/auth/Signup'

// Donor
import DonorDashboard from './pages/donor/DonorDashboard'
import AddDonation from './pages/donor/AddDonation'
import MyDonations from './pages/donor/MyDonations'
import DonationHistory from './pages/donor/DonationHistory'

// NGO
import NGODashboard from './pages/ngo/NGODashboard'
import BrowseDonations from './pages/ngo/BrowseDonations'
import DonationDetails from './pages/ngo/DonationDetails'
import NGORequests from './pages/ngo/NGORequests'
import SplitAllocation from './pages/ngo/SplitAllocation'

// Volunteer
import VolunteerDashboard from './pages/volunteer/VolunteerDashboard'
import VolunteerTasks from './pages/volunteer/VolunteerTasks'
import VolunteerHistory from './pages/volunteer/VolunteerHistory'
import TaskVerification from './pages/volunteer/TaskVerification'
import DeliveryTracking from './pages/volunteer/DeliveryTracking'
import VolunteerRewards from './pages/volunteer/VolunteerRewards'
import QRVerification from './pages/volunteer/QRVerification'
import VolunteerSettings from './pages/volunteer/VolunteerSettings'

// Admin
import AdminDashboard from './pages/admin/AdminDashboard'
import UserManagement from './pages/admin/UserManagement'
import DonationManagement from './pages/admin/DonationManagement'
import FoodSafetyReview from './pages/admin/FoodSafetyReview'
import DeliveryMonitoring from './pages/admin/DeliveryMonitoring'
import Reports from './pages/admin/Reports.jsx'

function App() {
  return (
    <BrowserRouter>
      <Routes>

        {/* Common */}
        <Route path="/" element={<Welcome />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />

        {/* Donor */}
        <Route path="/donor" element={<DonorDashboard />} />
        <Route path="/donor/add-donation" element={<AddDonation />} />
        <Route path="/donor/my-donations" element={<MyDonations />} />
        <Route path="/donor/donation-history" element={<DonationHistory />} />

        {/* NGO */}
        <Route path="/ngo" element={<NGODashboard />} />
        <Route path="/ngo/browse" element={<BrowseDonations />} />
        <Route path="/ngo/donation/:id" element={<DonationDetails />} />
        <Route path="/ngo/requests" element={<NGORequests />} />
        <Route path="/ngo/split-allocation" element={<SplitAllocation />} />

        {/* Volunteer */}
        <Route path="/volunteer" element={<VolunteerDashboard />} />
        <Route path="/volunteer/tasks" element={<VolunteerTasks />} />
        <Route path="/volunteer/history" element={<VolunteerHistory />} />
        <Route path="/volunteer/verification" element={<TaskVerification />} />
        <Route path="/volunteer/tracking" element={<DeliveryTracking />} />
        <Route path="/volunteer/rewards" element={<VolunteerRewards />} />
        <Route path="/volunteer/qr-verification" element={<QRVerification />} />
        <Route path="/volunteer/settings" element={<VolunteerSettings />} />

        {/* Admin */}
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="/admin/users" element={<UserManagement />} />
        <Route path="/admin/donations" element={<DonationManagement />} />
        <Route path="/admin/reviews" element={<FoodSafetyReview />} />
        <Route path="/admin/deliveries" element={<DeliveryMonitoring />} />
        <Route path="/admin/reports" element={<Reports />} />

      </Routes>
    </BrowserRouter>
  )
}

export default App
