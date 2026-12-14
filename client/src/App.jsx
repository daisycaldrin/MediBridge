
import { useState } from 'react'
import './App.css'
import { loginUser, logoutUser } from './services/api'

import Dashboard from './components/Dashboard'
import Inventory from './components/Inventory'
import Requests from './components/Requests'
import Transfers from './components/Transfers'
import Register from './components/Register'

function App() {
  const [showLogin, setShowLogin] = useState(false)
  const [showRegister, setShowRegister] = useState(false)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  const [loggedIn, setLoggedIn] = useState(
    Boolean(localStorage.getItem('token'))
  )

  const [activePage, setActivePage] = useState('dashboard')

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoading(true)
    setMessage('')

    try {
      await loginUser({ username, password })
      setLoggedIn(true)
      setActivePage('dashboard')
      setShowLogin(false)
      setShowRegister(false)
      setPassword('')
      setUsername('')
    } catch (error) {
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logoutUser()
    setLoggedIn(false)
    setShowLogin(false)
    setShowRegister(false)
    setActivePage('dashboard')
    setUsername('')
    setPassword('')
    setMessage('')
  }

  const openLogin = () => {
    setShowLogin(true)
    setShowRegister(false)
    setMessage('')
  }

  const openRegister = () => {
    setShowRegister(true)
    setShowLogin(false)
    setMessage('')
  }

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard':
        return <Dashboard />
      case 'inventory':
        return <Inventory />
      case 'requests':
        return <Requests />
      case 'transfers':
        return <Transfers />
      default:
        return <Dashboard />
    }
  }

  return (
    <div className="app">
      <header className="navbar">
        <a href="#home" className="logo">
          Medi<span>Bridge</span>
        </a>

        {loggedIn ? (
          <nav className="dashboard-navigation">
            <button
              className={activePage === 'dashboard' ? 'active' : ''}
              onClick={() => setActivePage('dashboard')}
            >
              Dashboard
            </button>

            <button
              className={activePage === 'inventory' ? 'active' : ''}
              onClick={() => setActivePage('inventory')}
            >
              Inventory
            </button>

            <button
              className={activePage === 'requests' ? 'active' : ''}
              onClick={() => setActivePage('requests')}
            >
              Requests
            </button>

            <button
              className={activePage === 'transfers' ? 'active' : ''}
              onClick={() => setActivePage('transfers')}
            >
              Transfers
            </button>
          </nav>
        ) : (
          <nav>
            <a href="#home">Home</a>
            <a href="#about">About Us</a>
            <a href="#how-it-works">How It Works</a>
            <a href="#contact">Contact</a>
          </nav>
        )}

        <div className="nav-actions">
          {loggedIn ? (
            <button
              onClick={handleLogout}
              className="auth-btn logout-btn"
            >
              <span>Logout</span>
              <span className="auth-icon">↗</span>
            </button>
          ) : (
            <>
              <button
                onClick={openLogin}
                className="auth-btn login-btn"
              >
                Login
              </button>

              <button
                onClick={openRegister}
                className="auth-btn signup-btn"
              >
                Get Started
                <span className="auth-icon">→</span>
              </button>
            </>
          )}
        </div>
      </header>

      {loggedIn ? (
        renderPage()
      ) : showRegister ? (
        <Register
          onRegistrationSuccess={() => {
  setShowRegister(false)
  setShowLogin(true)
  setMessage('Account created successfully. Please log in.')
}}
          onBackToLogin={openLogin}
        />
      ) : showLogin ? (
        <main className="login-section">
          <div className="login-container">
            <h1>Welcome Back</h1>
            <p>Sign in to your MediBridge facility account.</p>

            <form onSubmit={handleLogin}>
              <label>Username</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Enter your username"
                required
              />

              <label>Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                required
              />

              {message && (
                <p className="error-message">{message}</p>
              )}

              <button type="submit" disabled={loading}>
                {loading ? 'Signing in...' : 'Login'}
              </button>
            </form>

            <button className="back-btn" onClick={openRegister}>
              Create an Account
            </button>

            <button
              className="back-btn"
              onClick={() => setShowLogin(false)}
            >
              Back to Home
            </button>
          </div>
        </main>
      ) : (
        <main>
          <section className="hero" id="home">
            <div className="hero-content">
              <span className="tagline">
                CONNECTING HEALTHCARE. SAVING LIVES.
              </span>

              <h1>
                The Right Medical
                Supplies, At The
                <span> Right Place.</span>
              </h1>

              <p>
                MediBridge connects healthcare facilities to
                coordinate medical supplies, reduce shortages
                and ensure essential resources reach the people
                who need them.
              </p>

              <div className="hero-buttons">
                <button className="primary-btn" onClick={openRegister}>
                  Join MediBridge →
                </button>

                <a href="#about" className="secondary-btn">
                  Learn More
                </a>
              </div>

              <div className="hero-note">
                <span>✓</span>
                Building a stronger healthcare supply network.
              </div>
            </div>

            <div className="hero-image">
              <img
                src="https://images.unsplash.com/photo-1584982751601-97dcc096659c?w=1000"
                alt="Healthcare professional in a medical facility"
              />

              <div className="image-card">
                <span className="image-icon">✚</span>
                <div>
                  <strong>Better Resource Coordination</strong>
                  <p>Healthcare facilities working together.</p>
                </div>
              </div>
            </div>
          </section>

          <section className="about" id="about">
            <span className="section-label">ABOUT MEDIBRIDGE</span>
            <h2>
              Connecting Facilities.
              <span> Improving Healthcare.</span>
            </h2>
            <p>
              Medical supplies should be available where they
              are needed most. MediBridge provides a platform
              where healthcare facilities can share information
              about available supplies, identify shortages and
              coordinate resource requests.
            </p>
          </section>

          <section className="features" id="how-it-works">
            <div className="section-heading">
              <span className="section-label">WHAT WE DO</span>
              <h2>One Platform. Better Coordination.</h2>
              <p>
                Helping healthcare facilities manage and
                coordinate their medical resources.
              </p>
            </div>

            <div className="feature-grid">
              <div className="feature-card">
                <div className="feature-icon">📦</div>
                <h3>Inventory Management</h3>
                <p>
                  Keep track of available medical supplies
                  and inventory across facilities.
                </p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">🔍</div>
                <h3>Identify Shortages</h3>
                <p>
                  Identify essential supplies that healthcare
                  facilities currently need.
                </p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">🤝</div>
                <h3>Resource Sharing</h3>
                <p>
                  Connect facilities with surplus supplies
                  to those experiencing shortages.
                </p>
              </div>
            </div>
          </section>

          <section className="contact" id="contact">
            <h2>Let's Strengthen Healthcare Together.</h2>
            <p>
              Join a network working towards better medical
              resource coordination.
            </p>
            <button className="primary-btn" onClick={openRegister}>
              Get Started →
            </button>
          </section>
        </main>
      )}

      <footer className="footer">
        <a href="#home" className="logo">
          Medi<span>Bridge</span>
        </a>
        <p>
          Connecting healthcare facilities through better
          medical resource coordination.
        </p>
        <small>© 2026 MediBridge. All rights reserved.</small>
      </footer>
    </div>
  )
}

export default App


