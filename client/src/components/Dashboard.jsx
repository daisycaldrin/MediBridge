
import { useEffect, useState } from 'react'
import {
  getInventory,
  getRequests,
  getTransfers,
  getCurrentUser,
} from '../services/api'
import './Dashboard.css'

function Dashboard() {
  const [inventory, setInventory] = useState([])
  const [requests, setRequests] = useState([])
  const [transfers, setTransfers] = useState([])
  const [currentUser, setCurrentUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadDashboard = async () => {
      try {
        const [
          inventoryData,
          requestData,
          transferData,
          userData,
        ] = await Promise.all([
          getInventory(),
          getRequests(),
          getTransfers(),
          getCurrentUser(),
        ])

        setInventory(inventoryData)
        setRequests(requestData)
        setTransfers(transferData)
        setCurrentUser(userData)
      } catch (err) {
        setError(err.message || 'Unable to load dashboard data.')
      } finally {
        setLoading(false)
      }
    }

    loadDashboard()
  }, [])

  const lowStockItems = inventory.filter(item => item.is_low_stock)

  const pendingRequests = requests.filter(
    request => request.status === 'pending'
  )

  const activeTransfers = transfers.filter(
    transfer =>
      transfer.status === 'pending' ||
      transfer.status === 'in_transit'
  )

  if (loading) {
    return (
      <div className="dashboard-message">
        Loading dashboard...
      </div>
    )
  }

  if (error) {
    return <div className="dashboard-error">{error}</div>
  }

  const dashboardStats = [
    {
      title: 'Total Inventory',
      value: inventory.length,
      color: 'primary',
    },
    {
      title: 'Low Stock Items',
      value: lowStockItems.length,
      color: 'warning',
    },
    {
      title: 'Pending Requests',
      value: pendingRequests.length,
      color: 'info',
    },
    {
      title: 'Active Transfers',
      value: activeTransfers.length,
      color: 'success',
    },
  ]

  return (
    <div className="dashboard container-fluid py-4">

      <div className="dashboard-heading d-flex justify-content-between align-items-center flex-wrap gap-3 mb-4">
        <div>
          <h1>Dashboard</h1>
          <p>Overview of your facility's medical resources.</p>
        </div>

        <span className="facility-label badge text-bg-light p-3">
          {currentUser?.facility_name || 'Facility not assigned'}
        </span>
      </div>

      <div className="row g-4 mb-4">
        {dashboardStats.map((stat) => (
          <div className="col-12 col-sm-6 col-xl-3" key={stat.title}>
            <div className={`card dashboard-card border-${stat.color} h-100 shadow-sm`}>
              <div className="card-body">
                <h3 className="card-title">{stat.title}</h3>
                <p className="display-6 fw-bold mb-0">
                  {stat.value}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <section className="dashboard-section card shadow-sm mb-4">
        <div className="card-body">
          <h2 className="card-title mb-3">Low Stock Inventory</h2>

          {lowStockItems.length === 0 ? (
            <p className="text-muted mb-0">
              No low-stock items at the moment.
            </p>
          ) : (
            <div className="list-group list-group-flush">
              {lowStockItems.map(item => (
                <div
                  className="list-group-item d-flex justify-content-between align-items-center flex-wrap gap-2"
                  key={item.id}
                >
                  <span>{item.name}</span>
                  <span className="badge text-bg-warning">
                    {item.quantity} {item.unit} remaining
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <section className="dashboard-section card shadow-sm">
        <div className="card-body">
          <h2 className="card-title mb-3">Recent Supply Requests</h2>

          {requests.length === 0 ? (
            <p className="text-muted mb-0">
              No supply requests yet.
            </p>
          ) : (
            <div className="list-group list-group-flush">
              {requests.slice(0, 5).map(request => (
                <div
                  className="list-group-item d-flex justify-content-between align-items-center flex-wrap gap-2"
                  key={request.id}
                >
                  <span>{request.inventory_item_name}</span>

                  <span className={`badge ${
                    request.status === 'approved'
                      ? 'text-bg-success'
                      : request.status === 'rejected'
                      ? 'text-bg-danger'
                      : request.status === 'completed'
                      ? 'text-bg-primary'
                      : 'text-bg-warning'
                  }`}>
                    {request.status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

    </div>
  )
}

export default Dashboard


