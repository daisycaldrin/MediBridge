
import { useEffect, useState } from 'react'
import { registerUser, getFacilities } from '../services/api'
import './Register.css'

function Register({ onRegistrationSuccess, onBackToLogin }) {
  const [facilities, setFacilities] = useState([])
  const [loadingFacilities, setLoadingFacilities] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const [formData, setFormData] = useState({
    username: '',
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    facility: '',
    phone_number: '',
  })

  useEffect(() => {
    const loadFacilities = async () => {
      try {
        const data = await getFacilities()
        setFacilities(data)
      } catch (err) {
        setError(err.message || 'Unable to load healthcare facilities.')
      } finally {
        setLoadingFacilities(false)
      }
    }

    loadFacilities()
  }, [])

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')

    if (formData.password.length < 8) {
      setError('Password must contain at least 8 characters.')
      return
    }

    setSubmitting(true)

    try {
      await registerUser({
        ...formData,
        facility: Number(formData.facility),
      })

      setMessage('Account created successfully! You can now log in.')

      setFormData({
        username: '',
        first_name: '',
        last_name: '',
        email: '',
        password: '',
        facility: '',
        phone_number: '',
      })

      if (onRegistrationSuccess) {
        onRegistrationSuccess()
      }
    } catch (err) {
      setError(err.message || 'Unable to create your account.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="register-section">
      <div className="register-container">
        <h1>Create Your Account</h1>
        <p>Join MediBridge and connect your healthcare facility.</p>

        {message && <p className="register-success">{message}</p>}
        {error && <p className="register-error">{error}</p>}

        <form onSubmit={handleSubmit}>
          <div className="register-field">
            <label>Username</label>
            <input
              type="text"
              name="username"
              value={formData.username}
              onChange={handleChange}
              placeholder="Choose a username"
              required
            />
          </div>

          <div className="register-name-fields">
            <div className="register-field">
              <label>First Name</label>
              <input
                type="text"
                name="first_name"
                value={formData.first_name}
                onChange={handleChange}
                placeholder="First name"
                required
              />
            </div>

            <div className="register-field">
              <label>Last Name</label>
              <input
                type="text"
                name="last_name"
                value={formData.last_name}
                onChange={handleChange}
                placeholder="Last name"
                required
              />
            </div>
          </div>

          <div className="register-field">
            <label>Email Address</label>
            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="Enter your email"
              required
            />
          </div>

          <div className="register-field">
            <label>Phone Number</label>
            <input
              type="tel"
              name="phone_number"
              value={formData.phone_number}
              onChange={handleChange}
              placeholder="Enter your phone number"
            />
          </div>

          <div className="register-field">
            <label>Healthcare Facility</label>
            <select
              name="facility"
              value={formData.facility}
              onChange={handleChange}
              required
              disabled={loadingFacilities || facilities.length === 0}
            >
              <option value="">
                {loadingFacilities
                  ? 'Loading facilities...'
                  : 'Select your facility'}
              </option>

              {facilities.map((facility) => (
                <option key={facility.id} value={facility.id}>
                  {facility.name}
                </option>
              ))}
            </select>
          </div>

          <div className="register-field">
            <label>Password</label>
            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Create a password"
              minLength="8"
              required
            />
            <small>Password must have at least 8 characters.</small>
          </div>

          <button
            type="submit"
            disabled={submitting || loadingFacilities || facilities.length === 0}
          >
            {submitting ? 'Creating Account...' : 'Create Account'}
          </button>
        </form>

        <p className="register-login-link">
          Already have an account?{' '}
          <button type="button" onClick={onBackToLogin}>
            Login
          </button>
        </p>
      </div>
    </main>
  )
}

export default Register
