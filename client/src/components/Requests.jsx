

import { useEffect, useState } from 'react'
import {
  getRequests,
  getAvailableInventory,
  getCurrentUser,
  createSupplyRequest,
  decideSupplyRequest,
} from '../services/api'
import './Requests.css'

function Requests() {
  const [requests, setRequests] = useState([])
  const [availableInventory, setAvailableInventory] = useState([])
  const [currentUser, setCurrentUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [processing, setProcessing] = useState(null)

  const [formData, setFormData] = useState({
    inventory_item: '',
    quantity_requested: '',
    reason: '',
  })

  const loadData = async () => {
    try {
      const [requestData, inventoryData, userData] = await Promise.all([
        getRequests(),
        getAvailableInventory(),
        getCurrentUser(),
      ])

      setRequests(requestData)
      setAvailableInventory(inventoryData)
      setCurrentUser(userData)
      setError('')
    } catch (err) {
      setError(err.message || 'Unable to load supply requests.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const handleDecision = async (requestId, decision) => {
    setError('')
    setMessage('')
    setProcessing(requestId)

    try {
      await decideSupplyRequest(requestId, decision)

      setMessage(`Request ${decision} successfully!`)
      await loadData()
    } catch (err) {
      setError(err.message || `Unable to ${decision} request.`)
    } finally {
      setProcessing(null)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setMessage('')

    const selectedItem = availableInventory.find(
      (item) => item.id === Number(formData.inventory_item)
    )

    if (!selectedItem) {
      setError('Please select an available supply.')
      return
    }

    const quantity = Number(formData.quantity_requested)

    if (quantity < 1 || quantity > selectedItem.quantity) {
      setError(`Enter a quantity between 1 and ${selectedItem.quantity}.`)
      return
    }

    setSubmitting(true)

    try {
      await createSupplyRequest({
        supplying_facility: selectedItem.facility,
        inventory_item: selectedItem.id,
        quantity_requested: quantity,
        reason: formData.reason,
      })

      setMessage('Supply request submitted successfully!')

      setFormData({
        inventory_item: '',
        quantity_requested: '',
        reason: '',
      })

      setShowForm(false)
      await loadData()
    } catch (err) {
      setError(err.message || 'Unable to submit supply request.')
    } finally {
      setSubmitting(false)
    }
  }

  const selectedItem = availableInventory.find(
    (item) => item.id === Number(formData.inventory_item)
  )

  if (loading) {
    return (
      <div className="container-fluid py-5 text-center">
        <div className="spinner-border text-primary" role="status">
          <span className="visually-hidden">Loading...</span>
        </div>
        <p className="text-secondary mt-3">
          Loading supply requests...
        </p>
      </div>
    )
  }

  return (
    <div className="requests-page container-fluid py-4">

      {/* Page Heading */}
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h1 className="fw-bold text-dark mb-2">
            Supply Requests
          </h1>
          <p className="text-secondary mb-0">
            Manage medical supply requests between facilities.
          </p>
        </div>

        <button
          className="btn btn-primary"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? 'Close Form' : '+ New Request'}
        </button>
      </div>

      {/* Feedback Messages */}
      {message && (
        <div className="alert alert-success" role="alert">
          {message}
        </div>
      )}

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {/* New Request Form */}
      {showForm && (
        <div className="card shadow-sm border-0 mb-4">
          <div className="card-body p-4">

            <h2 className="h5 fw-bold mb-4">
              Create Supply Request
            </h2>

            <form onSubmit={handleSubmit}>
              <div className="mb-3">
                <label className="form-label fw-semibold">
                  Available Medical Supply
                </label>

                <select
                  className="form-select"
                  name="inventory_item"
                  value={formData.inventory_item}
                  onChange={handleChange}
                  required
                >
                  <option value="">
                    Select a medical supply
                  </option>

                  {availableInventory.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.name} - {item.facility_name} (
                      {item.quantity} {item.unit} available)
                    </option>
                  ))}
                </select>

                {availableInventory.length === 0 && (
                  <div className="form-text text-danger">
                    No surplus supplies are currently available
                    from other facilities.
                  </div>
                )}
              </div>

              <div className="mb-3">
                <label className="form-label fw-semibold">
                  Quantity Requested
                </label>

                <input
                  className="form-control"
                  type="number"
                  name="quantity_requested"
                  min="1"
                  max={selectedItem?.quantity || undefined}
                  value={formData.quantity_requested}
                  onChange={handleChange}
                  required
                />

                {selectedItem && (
                  <div className="form-text">
                    Available quantity: {selectedItem.quantity}{' '}
                    {selectedItem.unit}
                  </div>
                )}
              </div>

              <div className="mb-4">
                <label className="form-label fw-semibold">
                  Reason for Request
                </label>

                <textarea
                  className="form-control"
                  name="reason"
                  rows="4"
                  value={formData.reason}
                  onChange={handleChange}
                  placeholder="Explain why your facility needs these supplies"
                  required
                />
              </div>

              <button
                type="submit"
                className="btn btn-success"
                disabled={
                  submitting || availableInventory.length === 0
                }
              >
                {submitting ? 'Submitting...' : 'Submit Request'}
              </button>
            </form>

          </div>
        </div>
      )}

      {/* Request History */}
      <div className="card shadow-sm border-0">
        <div className="card-body p-4">

          <div className="d-flex justify-content-between align-items-center mb-3">
            <h2 className="h5 fw-bold mb-0">
              Request History
            </h2>

            <span className="badge text-bg-secondary">
              {requests.length} requests
            </span>
          </div>

          {requests.length === 0 ? (
            <div className="alert alert-light border mb-0">
              No supply requests found.
            </div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0">
                <thead className="table-light">
                  <tr>
                    <th>Item</th>
                    <th>Requesting Facility</th>
                    <th>Supplying Facility</th>
                    <th>Quantity</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {requests.map((request) => {
                    const canDecide =
                      Number(request.supplying_facility) ===
                      Number(currentUser?.facility_id)

                    return (
                      <tr key={request.id}>
                        <td className="fw-semibold">
                          {request.inventory_item_name}
                        </td>

                        <td>{request.requesting_facility_name}</td>

                        <td>{request.supplying_facility_name}</td>

                        <td>{request.quantity_requested}</td>

                        <td>
                          <span
                            className={`badge ${
                              request.status === 'pending'
                                ? 'text-bg-warning'
                                : request.status === 'approved'
                                  ? 'text-bg-success'
                                  : request.status === 'rejected'
                                    ? 'text-bg-danger'
                                    : 'text-bg-primary'
                            }`}
                          >
                            {request.status}
                          </span>
                        </td>

                        <td>
                          {request.status === 'pending' && canDecide && (
                            <div className="d-flex gap-2">
                              <button
                                className="btn btn-sm btn-success"
                                onClick={() =>
                                  handleDecision(request.id, 'approved')
                                }
                                disabled={processing !== null}
                              >
                                {processing === request.id
                                  ? 'Processing...'
                                  : 'Approve'}
                              </button>

                              <button
                                className="btn btn-sm btn-danger"
                                onClick={() =>
                                  handleDecision(request.id, 'rejected')
                                }
                                disabled={processing !== null}
                              >
                                Reject
                              </button>
                            </div>
                          )}

                          {request.status === 'pending' && !canDecide && (
                            <span className="text-secondary small">
                              Awaiting decision
                            </span>
                          )}

                          {request.status !== 'pending' && (
                            <span className="text-secondary small">
                              No action required
                            </span>
                          )}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}

        </div>
      </div>

    </div>
  )
}

export default Requests

