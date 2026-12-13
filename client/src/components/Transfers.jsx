
import { useEffect, useState } from 'react'
import {
  getTransfers,
  getRequests,
  createTransfer,
  updateTransferStatus,
} from '../services/api'
import './Transfers.css'

function Transfers() {
  const [transfers, setTransfers] = useState([])
  const [requests, setRequests] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [processing, setProcessing] = useState(null)

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')

      const [transfersData, requestsData] = await Promise.all([
        getTransfers(),
        getRequests(),
      ])

      setTransfers(transfersData)
      setRequests(requestsData)
    } catch (err) {
      setError(err.message || 'Unable to load transfers.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const existingRequestIds = transfers.map(
    (transfer) => Number(transfer.supply_request)
  )

  const approvedRequests = requests.filter(
    (request) =>
      request.status === 'approved' &&
      !existingRequestIds.includes(Number(request.id))
  )

  const handleCreateTransfer = async (requestId) => {
    try {
      setProcessing(requestId)
      setError('')
      setMessage('')

      await createTransfer(requestId)

      setMessage('Transfer created successfully.')
      await loadData()
    } catch (err) {
      setError(err.message || 'Unable to create transfer.')
    } finally {
      setProcessing(null)
    }
  }

  const handleStatusUpdate = async (transferId, status) => {
    try {
      setProcessing(transferId)
      setError('')
      setMessage('')

      await updateTransferStatus(transferId, status)

      setMessage(
        status === 'in_transit'
          ? 'Transfer dispatched successfully.'
          : 'Transfer marked as delivered.'
      )

      await loadData()
    } catch (err) {
      setError(err.message || 'Unable to update transfer.')
    } finally {
      setProcessing(null)
    }
  }

  if (loading) {
    return (
      <div className="transfers-page container-fluid py-4">
        <div className="text-center py-5">
          <div className="spinner-border text-info" role="status">
            <span className="visually-hidden">Loading...</span>
          </div>
          <p className="mt-3 text-secondary">Loading transfers...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="transfers-page container-fluid py-4">

      <div className="mb-4">
        <h2 className="fw-bold text-dark">Supply Transfers</h2>
        <p className="text-secondary">
          Manage approved supply requests and track deliveries.
        </p>
      </div>

      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}

      {message && (
        <div className="alert alert-success" role="alert">
          {message}
        </div>
      )}

      {/* Approved Requests */}
      <div className="card shadow-sm border-0 mb-4">
        <div className="card-body p-4">

          <div className="d-flex justify-content-between align-items-center mb-3">
            <h3 className="h5 fw-bold mb-0">
              Approved Requests
            </h3>

            <span className="badge text-bg-primary">
              {approvedRequests.length} waiting
            </span>
          </div>

          {approvedRequests.length === 0 ? (
            <div className="alert alert-light border mb-0">
              No approved requests are waiting for transfer.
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
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {approvedRequests.map((request) => (
                    <tr key={request.id}>
                      <td className="fw-semibold">
                        {request.inventory_item_name}
                      </td>
                      <td>{request.requesting_facility_name}</td>
                      <td>{request.supplying_facility_name}</td>
                      <td>{request.quantity_requested}</td>
                      <td>
                        <button
                          className="btn btn-sm btn-primary"
                          onClick={() => handleCreateTransfer(request.id)}
                          disabled={processing !== null}
                        >
                          {processing === request.id
                            ? 'Creating...'
                            : 'Create Transfer'}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

        </div>
      </div>

      {/* Transfer History */}
      <div className="card shadow-sm border-0">
        <div className="card-body p-4">

          <div className="d-flex justify-content-between align-items-center mb-3">
            <h3 className="h5 fw-bold mb-0">
              Transfer History
            </h3>

            <span className="badge text-bg-secondary">
              {transfers.length} transfers
            </span>
          </div>

          {transfers.length === 0 ? (
            <div className="alert alert-light border mb-0">
              No transfers have been created yet.
            </div>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover align-middle mb-0">
                <thead className="table-light">
                  <tr>
                    <th>Item</th>
                    <th>Sending Facility</th>
                    <th>Receiving Facility</th>
                    <th>Quantity</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {transfers.map((transfer) => (
                    <tr key={transfer.id}>
                      <td className="fw-semibold">
                        {transfer.inventory_item_name}
                      </td>

                      <td>{transfer.sending_facility_name}</td>

                      <td>{transfer.receiving_facility_name}</td>

                      <td>{transfer.quantity_transferred}</td>

                      <td>
                        {transfer.status === 'pending' && (
                          <span className="badge text-bg-warning">
                            Pending
                          </span>
                        )}

                        {transfer.status === 'in_transit' && (
                          <span className="badge text-bg-primary">
                            In Transit
                          </span>
                        )}

                        {transfer.status === 'delivered' && (
                          <span className="badge text-bg-success">
                            Delivered
                          </span>
                        )}
                      </td>

                      <td>
                        {transfer.status === 'pending' && (
                          <button
                            className="btn btn-sm btn-primary"
                            onClick={() =>
                              handleStatusUpdate(
                                transfer.id,
                                'in_transit'
                              )
                            }
                            disabled={processing !== null}
                          >
                            {processing === transfer.id
                              ? 'Updating...'
                              : 'Dispatch'}
                          </button>
                        )}

                        {transfer.status === 'in_transit' && (
                          <button
                            className="btn btn-sm btn-success"
                            onClick={() =>
                              handleStatusUpdate(
                                transfer.id,
                                'delivered'
                              )
                            }
                            disabled={processing !== null}
                          >
                            {processing === transfer.id
                              ? 'Updating...'
                              : 'Mark Delivered'}
                          </button>
                        )}

                        {transfer.status === 'delivered' && (
                          <span className="text-success fw-semibold">
                            Completed
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

        </div>
      </div>

    </div>
  )
}

export default Transfers
