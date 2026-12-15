

import { useEffect, useState } from 'react'
import './App.css'
import { apiRequest } from './api'

function App() {
  const [token, setToken] = useState(sessionStorage.getItem('adminToken'))
  const [dashboard, setDashboard] = useState(null)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const [page, setPage] = useState('Dashboard')

  const [facilities, setFacilities] = useState([])
  const [facilitiesLoading, setFacilitiesLoading] = useState(false)
  const [facilitiesError, setFacilitiesError] = useState('')

  const [users, setUsers] = useState([])
  const [usersLoading, setUsersLoading] = useState(false)
  const [usersError, setUsersError] = useState('')
  const [roleEdits, setRoleEdits] = useState({})
  const [roleSaving, setRoleSaving] = useState(null)
  const [roleMessage, setRoleMessage] = useState('')

  const [inventory, setInventory] = useState([])
  const [inventoryLoading, setInventoryLoading] = useState(false)
  const [inventoryError, setInventoryError] = useState('')

  const [requests, setRequests] = useState([])
  const [requestsLoading, setRequestsLoading] = useState(false)
  const [requestsError, setRequestsError] = useState('')

  const [transfers, setTransfers] = useState([])
  const [transfersLoading, setTransfersLoading] = useState(false)
  const [transfersError, setTransfersError] = useState('')

  async function loadDashboard() {
    const data = await apiRequest('/administration/dashboard/')
    setDashboard(data)
  }

  async function loadFacilities() {
    setFacilitiesLoading(true)
    setFacilitiesError('')

    try {
      const data = await apiRequest('/administration/facilities/')
      setFacilities(data)
    } catch (err) {
      setFacilitiesError(err.message || 'Could not load facilities.')
    } finally {
      setFacilitiesLoading(false)
    }
  }

  async function loadUsers() {
    setUsersLoading(true)
    setUsersError('')

    try {
      const data = await apiRequest('/administration/users/')
      setUsers(data)
    } catch (err) {
      setUsersError(err.message || 'Could not load users.')
    } finally {
      setUsersLoading(false)
    }
  }

  async function handleRoleUpdate(userId) {
    const role = roleEdits[userId]
    if (!role) return

    setRoleSaving(userId)
    setRoleMessage('')
    setUsersError('')

    try {
      await apiRequest(`/administration/users/${userId}/role/`, {
        method: 'PATCH',
        body: JSON.stringify({ role }),
      })
      setRoleMessage('User role updated successfully.')
      setRoleEdits(prev => {
        const updated = { ...prev }
        delete updated[userId]
        return updated
      })
      await loadUsers()
    } catch (err) {
      setUsersError(err.message || 'Could not update user role.')
    } finally {
      setRoleSaving(null)
    }
  }

  async function loadInventory() {
    setInventoryLoading(true)
    setInventoryError('')

    try {
      const data = await apiRequest('/administration/inventory/')
      setInventory(data)
    } catch (err) {
      setInventoryError(err.message || 'Could not load inventory.')
    } finally {
      setInventoryLoading(false)
    }
  }

  async function loadRequests() {
    setRequestsLoading(true)
    setRequestsError('')

    try {
      const data = await apiRequest('/administration/requests/')
      setRequests(data)
    } catch (err) {
      setRequestsError(err.message || 'Could not load supply requests.')
    } finally {
      setRequestsLoading(false)
    }
  }

  async function loadTransfers() {
    setTransfersLoading(true)
    setTransfersError('')

    try {
      const data = await apiRequest('/administration/transfers/')
      setTransfers(data)
    } catch (err) {
      setTransfersError(err.message || 'Could not load transfers.')
    } finally {
      setTransfersLoading(false)
    }
  }

  useEffect(() => {
    if (token) {
      loadDashboard().catch(() => {
        sessionStorage.removeItem('adminToken')
        setToken(null)
      })
    }
  }, [])

  async function handleLogin(event) {
    event.preventDefault()
    setError('')
    setLoading(true)

    try {
      const result = await apiRequest('/accounts/login/', {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      })

      sessionStorage.setItem('adminToken', result.token)
      setToken(result.token)

      await loadDashboard()
      setPassword('')
    } catch (err) {
      sessionStorage.removeItem('adminToken')
      setToken(null)
      setDashboard(null)
      setError(
        'Login failed. Check your details and ensure you have administrator access.'
      )
    } finally {
      setLoading(false)
    }
  }

  function handleLogout() {
    sessionStorage.removeItem('adminToken')
    setToken(null)
    setDashboard(null)
    setUsername('')
    setPassword('')
    setError('')
    setPage('Dashboard')
  }

  function navigateTo(selectedPage) {
    setPage(selectedPage)

    if (selectedPage === 'Facilities') loadFacilities()
    if (selectedPage === 'Users') loadUsers()
    if (selectedPage === 'Inventory') loadInventory()
    if (selectedPage === 'Supply Requests') loadRequests()
    if (selectedPage === 'Transfers') loadTransfers()
  }

  if (!token) {
    return (
      <div className="login-page">
        <form className="login-card" onSubmit={handleLogin}>
          <h1>
            Medi<span>Bridge</span>
          </h1>

          <p className="login-subtitle">Administrator Portal</p>

          <h2>Sign in</h2>
          <p>Access the MediBridge management dashboard.</p>

          <label>Username</label>
          <input
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Enter administrator username"
            required
          />

          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter password"
            required
          />

          {error && <div className="login-error">{error}</div>}

          <button
            type="submit"
            className="login-button"
            disabled={loading}
          >
            {loading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>
      </div>
    )
  }

  if (!dashboard) {
    return (
      <p className="loading-message">
        Loading administration dashboard...
      </p>
    )
  }

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <h2>
          Medi<span>Bridge</span>
        </h2>

        <p className="admin-label">ADMINISTRATION</p>

        <nav>
          {[
            'Dashboard',
            'Facilities',
            'Users',
            'Inventory',
            'Supply Requests',
            'Transfers',
          ].map((item) => (
            <a
              href="#"
              key={item}
              className={page === item ? 'active' : ''}
              onClick={(e) => {
                e.preventDefault()
                navigateTo(item)
              }}
            >
              {item}
            </a>
          ))}
        </nav>

        <div className="sidebar-bottom">
          Administrator Portal
        </div>
      </aside>

      <main className="main-content">
        <header>
          <div>
            <h1>{page}</h1>
            <p>Welcome to MediBridge Administration</p>
          </div>

          <div className="admin-profile">
            <span>Administrator</span>
            <div className="avatar">A</div>

            <button
              type="button"
              className="logout-button"
              onClick={handleLogout}
            >
              Logout
            </button>
          </div>
        </header>

        {page === 'Dashboard' && (
          <>
            <section className="welcome">
              <h2>Healthcare Supply Management</h2>
              <p>
                Monitor facilities, medical inventory, requests and transfers
                from one place.
              </p>
            </section>

            <section className="stats">
              <div className="stat-card">
                <p>Registered Facilities</p>
                <h2>{dashboard.facilities}</h2>
              </div>

              <div className="stat-card">
                <p>Registered Users</p>
                <h2>{dashboard.users}</h2>
              </div>

              <div className="stat-card">
                <p>Inventory Items</p>
                <h2>{dashboard.inventory_items}</h2>
              </div>

              <div className="stat-card">
                <p>Pending Requests</p>
                <h2>{dashboard.pending_requests}</h2>
              </div>
            </section>

            <section className="content-card">
              <h2>System Overview</h2>
              <p>Pending transfers: {dashboard.pending_transfers}</p>
              <p>Low-stock items: {dashboard.low_stock_items}</p>
            </section>
          </>
        )}

        {page === 'Facilities' && (
          <section className="content-card">
            <div className="section-heading">
              <div>
                <h2>Registered Healthcare Facilities</h2>
                <p>
                  View facilities registered on the MediBridge platform.
                </p>
              </div>

              <button onClick={loadFacilities} disabled={facilitiesLoading}>
                {facilitiesLoading ? 'Refreshing...' : 'Refresh'}
              </button>
            </div>

            {facilitiesLoading && <p>Loading facilities...</p>}
            {facilitiesError && (
              <p className="login-error">{facilitiesError}</p>
            )}

            {!facilitiesLoading && !facilitiesError && (
              <>
                <p className="facility-count">
                  Total facilities: {facilities.length}
                </p>

                <div className="table-container">
                  <table className="facilities-table">
                    <thead>
                      <tr>
                        <th>Facility</th>
                        <th>Type</th>
                        <th>Registration No.</th>
                        <th>County</th>
                        <th>Town</th>
                        <th>Phone</th>
                        <th>Email</th>
                      </tr>
                    </thead>

                    <tbody>
                      {facilities.map((facility) => (
                        <tr key={facility.id}>
                          <td>{facility.name}</td>
                          <td>{facility.facility_type.replaceAll('_', ' ')}</td>
                          <td>{facility.registration_number}</td>
                          <td>{facility.county}</td>
                          <td>{facility.town}</td>
                          <td>{facility.phone_number || '—'}</td>
                          <td>{facility.email || '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </section>
        )}

        {page === 'Users' && (
          <section className="content-card">
            <div className="section-heading">
              <div>
                <h2>Registered Users</h2>
                <p>View accounts registered on the MediBridge platform.</p>
              </div>

              <button onClick={loadUsers} disabled={usersLoading}>
                {usersLoading ? 'Refreshing...' : 'Refresh'}
              </button>
            </div>

            {usersLoading && <p>Loading users...</p>}
            {usersError && <p className="login-error">{usersError}</p>}
            {roleMessage && <p>{roleMessage}</p>}

            {!usersLoading && !usersError && (
              <>
                <p className="facility-count">
                  Total users: {users.length}
                </p>

                <div className="table-container">
                  <table className="facilities-table">
                    <thead>
                      <tr>
                        <th>Username</th>
                        <th>Full Name</th>
                        <th>Email</th>
                        <th>Role</th>
                        <th>Facility</th>
                        <th>Status</th>
                      </tr>
                    </thead>

                    <tbody>
                      {users.map((user) => (
                        <tr key={user.id}>
                          <td>{user.username}</td>
                          <td>
                            {[user.first_name, user.last_name]
                              .filter(Boolean)
                              .join(' ') || '—'}
                          </td>
                          <td>{user.email || '—'}</td>
                          <td>
                            {user.facility && ['staff', 'facility_admin'].includes(user.role) ? (
                              <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                                <select
                                  value={roleEdits[user.id] ?? user.role}
                                  onChange={e => setRoleEdits(prev => ({
                                    ...prev,
                                    [user.id]: e.target.value,
                                  }))}
                                >
                                  <option value="staff">Staff</option>
                                  <option value="facility_admin">Facility Admin</option>
                                </select>
                                <button
                                  onClick={() => handleRoleUpdate(user.id)}
                                  disabled={roleSaving === user.id}
                                >
                                  {roleSaving === user.id ? 'Saving...' : 'Save'}
                                </button>
                              </div>
                            ) : (user.role || '?')}
                          </td>
                          <td>{user.facility || '—'}</td>
                          <td>{user.is_active ? 'Active' : 'Inactive'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </section>
        )}

        {page === 'Inventory' && (
          <section className="content-card">
            <div className="section-heading">
              <div>
                <h2>Medical Inventory</h2>
                <p>
                  Monitor stock levels across registered healthcare facilities.
                </p>
              </div>

              <button onClick={loadInventory} disabled={inventoryLoading}>
                {inventoryLoading ? 'Refreshing...' : 'Refresh'}
              </button>
            </div>

            {inventoryLoading && <p>Loading inventory...</p>}
            {inventoryError && (
              <p className="login-error">{inventoryError}</p>
            )}

            {!inventoryLoading && !inventoryError && (
              <>
                <p className="facility-count">
                  Total inventory items: {inventory.length}
                </p>

                <div className="table-container">
                  <table className="facilities-table">
                    <thead>
                      <tr>
                        <th>Item</th>
                        <th>Category</th>
                        <th>Facility</th>
                        <th>Quantity</th>
                        <th>Minimum Stock</th>
                        <th>Stock Status</th>
                        <th>Expiry Date</th>
                      </tr>
                    </thead>

                    <tbody>
                      {inventory.map((item) => (
                        <tr key={item.id}>
                          <td>{item.name}</td>
                          <td>{item.category}</td>
                          <td>{item.facility}</td>
                          <td>{item.quantity} {item.unit}</td>
                          <td>{item.minimum_stock_level}</td>
                          <td>{item.is_low_stock ? 'Low Stock' : 'In Stock'}</td>
                          <td>{item.expiry_date || '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </section>
        )}

        {page === 'Supply Requests' && (
          <section className="content-card">
            <div className="section-heading">
              <div>
                <h2>Supply Requests</h2>
                <p>Monitor medical supply requests between facilities.</p>
              </div>

              <button onClick={loadRequests} disabled={requestsLoading}>
                {requestsLoading ? 'Refreshing...' : 'Refresh'}
              </button>
            </div>

            {requestsLoading && <p>Loading supply requests...</p>}
            {requestsError && (
              <p className="login-error">{requestsError}</p>
            )}

            {!requestsLoading && !requestsError && (
              <>
                <p className="facility-count">
                  Total supply requests: {requests.length}
                </p>

                <div className="table-container">
                  <table className="facilities-table">
                    <thead>
                      <tr>
                        <th>Request ID</th>
                        <th>Requesting Facility</th>
                        <th>Supplying Facility</th>
                        <th>Medical Item</th>
                        <th>Quantity</th>
                        <th>Reason</th>
                        <th>Status</th>
                        <th>Request Date</th>
                      </tr>
                    </thead>

                    <tbody>
                      {requests.map((request) => (
                        <tr key={request.id}>
                          <td>#{request.id}</td>
                          <td>{request.requesting_facility}</td>
                          <td>{request.supplying_facility}</td>
                          <td>{request.inventory_item}</td>
                          <td>{request.quantity_requested}</td>
                          <td>{request.reason || '—'}</td>
                          <td>{request.status}</td>
                          <td>
                            {request.request_date
                              ? new Date(request.request_date).toLocaleDateString()
                              : '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </section>
        )}

        {page === 'Transfers' && (
          <section className="content-card">
            <div className="section-heading">
              <div>
                <h2>Medical Supply Transfers</h2>
                <p>
                  Monitor movement of medical supplies between facilities.
                </p>
              </div>

              <button onClick={loadTransfers} disabled={transfersLoading}>
                {transfersLoading ? 'Refreshing...' : 'Refresh'}
              </button>
            </div>

            {transfersLoading && <p>Loading transfers...</p>}
            {transfersError && (
              <p className="login-error">{transfersError}</p>
            )}

            {!transfersLoading && !transfersError && (
              <>
                <p className="facility-count">
                  Total transfers: {transfers.length}
                </p>

                <div className="table-container">
                  <table className="facilities-table">
                    <thead>
                      <tr>
                        <th>Transfer ID</th>
                        <th>Medical Item</th>
                        <th>Sending Facility</th>
                        <th>Receiving Facility</th>
                        <th>Quantity</th>
                        <th>Status</th>
                        <th>Transfer Date</th>
                        <th>Delivery Date</th>
                      </tr>
                    </thead>

                    <tbody>
                      {transfers.map((transfer) => (
                        <tr key={transfer.id}>
                          <td>#{transfer.id}</td>
                          <td>{transfer.inventory_item}</td>
                          <td>{transfer.sending_facility}</td>
                          <td>{transfer.receiving_facility}</td>
                          <td>{transfer.quantity_transferred}</td>
                          <td>{transfer.status}</td>
                          <td>
                            {transfer.transfer_date
                              ? new Date(transfer.transfer_date).toLocaleDateString()
                              : '—'}
                          </td>
                          <td>
                            {transfer.delivery_date
                              ? new Date(transfer.delivery_date).toLocaleDateString()
                              : '—'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </section>
        )}
      </main>
    </div>
  )
}

export default App
