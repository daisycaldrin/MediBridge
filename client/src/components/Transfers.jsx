
import { useEffect, useState } from 'react'
import {
  getTransfers,
  getRequests,
  getCurrentUser,
  createTransfer,
  updateTransferStatus,
  initiateTransportPayment,
  getTransportPaymentStatus,
} from '../services/api'
import './Transfers.css'

function Transfers() {
  const [transfers, setTransfers] = useState([])
  const [requests, setRequests] = useState([])
  const [currentUser, setCurrentUser] = useState(null)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [processing, setProcessing] = useState(null)

  const [phoneNumbers, setPhoneNumbers] = useState({})
  const [paymentStatuses, setPaymentStatuses] = useState({})
  const [transportCosts, setTransportCosts] = useState({})

  const loadData = async () => {
    try {
      setLoading(true)
      setError('')

      const [transfersData, requestsData, userData] = await Promise.all([
        getTransfers(),
        getRequests(),
        getCurrentUser(),
      ])

      setTransfers(transfersData)
      setRequests(requestsData)
      setCurrentUser(userData)

      const paymentResults = await Promise.all(
        transfersData
          .filter((transfer) => Number(transfer.transport_cost) > 0)
          .map(async (transfer) => {
            try {
              const payment = await getTransportPaymentStatus(transfer.id)
              return [transfer.id, payment]
            } catch (err) {
              console.error(
                `Unable to load payment status for transfer ${transfer.id}:`,
                err
              )
              return [transfer.id, null]
            }
          })
      )

      setPaymentStatuses((previous) => {
        const updated = { ...previous }

        paymentResults.forEach(([transferId, payment]) => {
          if (payment) {
            updated[transferId] = payment
          }
        })

        return updated
      })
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

  const isFacilityAdmin = currentUser?.role === 'facility_admin'

  const handleCreateTransfer = async (requestId) => {
    const request = approvedRequests.find(
      (item) => Number(item.id) === Number(requestId)
    )

    if (!request) {
      setError('Approved request could not be found.')
      return
    }

    if (
      Number(currentUser?.facility_id) !==
      Number(request.supplying_facility)
    ) {
      setError('Only the supplying facility can create this transfer.')
      return
    }

    const transportCost = Number(transportCosts[requestId] || 0)

    if (
      !Number.isFinite(transportCost) ||
      transportCost < 0 ||
      !Number.isInteger(transportCost)
    ) {
      setError('Enter a valid whole-number transport cost.')
      return
    }

    try {
      setProcessing(requestId)
      setError('')
      setMessage('')

      await createTransfer(requestId, transportCost)

      setMessage('Transfer created successfully.')
      setTransportCosts((previous) => ({
        ...previous,
        [requestId]: '',
      }))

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

  const handleInitiatePayment = async (transferId) => {
    const phoneNumber = phoneNumbers[transferId]?.trim()

    if (!phoneNumber) {
      setError('Enter the M-Pesa phone number before continuing.')
      return
    }

    try {
      setProcessing(transferId)
      setError('')
      setMessage('')

      const result = await initiateTransportPayment(
        transferId,
        phoneNumber
      )

      setPaymentStatuses((previous) => ({
        ...previous,
        [transferId]: result,
      }))

      if (result.payment_status === 'paid') {
        setMessage('Transport payment confirmed successfully.')
      } else {
        setMessage(
          result.message ||
          'Payment request submitted. Check your phone and enter your M-Pesa PIN.'
        )
      }

      await loadData()
    } catch (err) {
      setError(err.message || 'Unable to initiate M-Pesa payment.')

      try {
        const result = await getTransportPaymentStatus(transferId)

        setPaymentStatuses((previous) => ({
          ...previous,
          [transferId]: result,
        }))
      } catch {
        // Keep the original error visible.
      }
    } finally {
      setProcessing(null)
    }
  }

  const handleCheckPayment = async (transferId) => {
    try {
      setProcessing(transferId)
      setError('')
      setMessage('')

      const result = await getTransportPaymentStatus(transferId)

      setPaymentStatuses((previous) => ({
        ...previous,
        [transferId]: result,
      }))

      if (result.payment_status === 'paid') {
        setMessage('M-Pesa payment has been confirmed.')
      } else if (result.payment_status === 'failed') {
        setMessage('M-Pesa payment was unsuccessful.')
      } else {
        setMessage(
          result.message ||
          `Current payment status: ${result.payment_status}.`
        )
      }
    } catch (err) {
      setError(err.message || 'Unable to check payment status.')
    } finally {
      setProcessing(null)
    }
  }

  const formatAmount = (amount) => {
    const value = Number(amount || 0)

    return `KSh ${value.toLocaleString('en-KE', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    })}`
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
            <h3 className="h5 fw-bold mb-0">Approved Requests</h3>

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
                    <th>Transport Cost</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {approvedRequests.map((request) => {
                    const isSupplyingFacility =
                      Number(currentUser?.facility_id) ===
                      Number(request.supplying_facility)

                    const canCreateTransfer =
                      isFacilityAdmin && isSupplyingFacility

                    return (
                      <tr key={request.id}>
                        <td className="fw-semibold">
                          {request.inventory_item_name}
                        </td>

                        <td>{request.requesting_facility_name}</td>

                        <td>{request.supplying_facility_name}</td>

                        <td>{request.quantity_requested}</td>

                        <td>
                          {canCreateTransfer ? (
                            <input
                              type="number"
                              min="0"
                              step="1"
                              className="form-control form-control-sm"
                              style={{ minWidth: '120px' }}
                              placeholder="KSh 0"
                              value={transportCosts[request.id] ?? ''}
                              onChange={(e) =>
                                setTransportCosts((previous) => ({
                                  ...previous,
                                  [request.id]: e.target.value,
                                }))
                              }
                              disabled={processing !== null}
                            />
                          ) : (
                            <span className="text-secondary">—</span>
                          )}
                        </td>

                        <td>
                          {canCreateTransfer ? (
                            <button
                              className="btn btn-sm btn-primary"
                              onClick={() => handleCreateTransfer(request.id)}
                              disabled={processing !== null}
                            >
                              {processing === request.id
                                ? 'Creating...'
                                : 'Create Transfer'}
                            </button>
                          ) : (
                            <span className="text-secondary">
                              Awaiting supplying facility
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

      {/* Transfer History */}
      <div className="card shadow-sm border-0">
        <div className="card-body p-4">
          <div className="d-flex justify-content-between align-items-center mb-3">
            <h3 className="h5 fw-bold mb-0">Transfer History</h3>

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
                    <th>Transport Cost</th>
                    <th>Status</th>
                    <th>Payment</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {transfers.map((transfer) => {
                    const isReceivingFacility =
                      Number(currentUser?.facility_id) ===
                      Number(transfer.receiving_facility)

                    const cost = Number(transfer.transport_cost || 0)
                    const payment = paymentStatuses[transfer.id]

                    const paymentStatus =
                      payment?.payment_status || 'not_checked'

                    const paymentPending =
                      paymentStatus === 'pending' ||
                      paymentStatus === 'initiated'

                    const paymentPaid = paymentStatus === 'paid'

                    return (
                      <tr key={transfer.id}>
                        <td className="fw-semibold">
                          {transfer.inventory_item_name}
                        </td>

                        <td>{transfer.sending_facility_name}</td>

                        <td>{transfer.receiving_facility_name}</td>

                        <td>{transfer.quantity_transferred}</td>

                        <td>{formatAmount(cost)}</td>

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
                          {cost <= 0 ? (
                            <span className="text-secondary">
                              No transport charge
                            </span>
                          ) : paymentPaid ? (
                            <div>
                              <span className="badge text-bg-success">
                                Paid
                              </span>

                              {payment.receipt_number && (
                                <small className="d-block mt-1">
                                  Receipt: {payment.receipt_number}
                                </small>
                              )}
                            </div>
                          ) : paymentPending ? (
                            <span className="badge text-bg-warning">
                              {paymentStatus === 'pending'
                                ? 'Pending'
                                : 'Awaiting payment'}
                            </span>
                          ) : paymentStatus === 'failed' ? (
                            <span className="badge text-bg-danger">
                              Failed
                            </span>
                          ) : (
                            <span className="text-secondary">
                              Not checked
                            </span>
                          )}
                        </td>

                        <td>
                          {cost > 0 && (
                            <div className="transfer-payment-actions">
                              {isReceivingFacility &&
                                transfer.status === 'pending' &&
                                !paymentPending &&
                                !paymentPaid && (
                                  <div className="mb-2">
                                    <input
                                      type="tel"
                                      className="form-control form-control-sm mb-2"
                                      placeholder="M-Pesa number (07XXXXXXXX)"
                                      value={phoneNumbers[transfer.id] || ''}
                                      onChange={(e) =>
                                        setPhoneNumbers((previous) => ({
                                          ...previous,
                                          [transfer.id]: e.target.value,
                                        }))
                                      }
                                    />

                                    <button
                                      className="btn btn-sm btn-success"
                                      onClick={() =>
                                        handleInitiatePayment(transfer.id)
                                      }
                                      disabled={processing !== null}
                                    >
                                      {processing === transfer.id
                                        ? 'Processing...'
                                        : 'Pay via M-Pesa'}
                                    </button>
                                  </div>
                                )}

                              {(isReceivingFacility || paymentPending) &&
                                !paymentPaid && (
                                  <button
                                    className="btn btn-sm btn-outline-primary"
                                    onClick={() =>
                                      handleCheckPayment(transfer.id)
                                    }
                                    disabled={processing !== null}
                                  >
                                    {processing === transfer.id
                                      ? 'Checking...'
                                      : 'Check Payment'}
                                  </button>
                                )}

                              {paymentStatus === 'not_checked' &&
                                !isReceivingFacility && (
                                  <button
                                    className="btn btn-sm btn-outline-primary"
                                    onClick={() =>
                                      handleCheckPayment(transfer.id)
                                    }
                                    disabled={processing !== null}
                                  >
                                    Check Payment
                                  </button>
                                )}
                            </div>
                          )}

                          {cost <= 0 && transfer.status === 'pending' && (
                            <button
                              className="btn btn-sm btn-primary"
                              onClick={() =>
                                handleStatusUpdate(transfer.id, 'in_transit')
                              }
                              disabled={processing !== null}
                            >
                              {processing === transfer.id
                                ? 'Updating...'
                                : 'Dispatch'}
                            </button>
                          )}

                          {transfer.status === 'pending' &&
                            cost > 0 &&
                            paymentPaid && (
                              <button
                                className="btn btn-sm btn-primary"
                                onClick={() =>
                                  handleStatusUpdate(transfer.id, 'in_transit')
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
                                handleStatusUpdate(transfer.id, 'delivered')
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

export default Transfers
