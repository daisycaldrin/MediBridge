

import { useEffect, useState } from 'react'
import {
  getInventory,
  createInventoryItem,
} from '../services/api'
import './Inventory.css'

function Inventory() {
  const [inventory, setInventory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')
  const [showForm, setShowForm] = useState(false)

  const [formData, setFormData] = useState({
    name: '',
    category: 'supplies',
    description: '',
    quantity: '',
    unit: '',
    minimum_stock_level: '',
    batch_number: '',
    expiry_date: '',
  })

  const loadInventory = async () => {
    try {
      const data = await getInventory()
      setInventory(data)
      setError('')
    } catch (err) {
      setError(err.message || 'Unable to load inventory.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadInventory()
  }, [])

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setMessage('')
    setError('')

    try {
      await createInventoryItem({
        ...formData,
        quantity: Number(formData.quantity),
        minimum_stock_level: Number(formData.minimum_stock_level),
        expiry_date: formData.expiry_date || null,
      })

      setMessage('Inventory item added successfully!')

      setFormData({
        name: '',
        category: 'supplies',
        description: '',
        quantity: '',
        unit: '',
        minimum_stock_level: '',
        batch_number: '',
        expiry_date: '',
      })

      setShowForm(false)
      setLoading(true)
      await loadInventory()
    } catch (err) {
      setError(err.message || 'Unable to add inventory item.')
    }
  }

  if (loading) {
    return (
      <div className="container-fluid py-4">
        <p>Loading inventory...</p>
      </div>
    )
  }

  return (
    <div className="inventory-page container-fluid py-4">

      {/* Page Heading */}
      <div className="inventory-heading d-flex justify-content-between align-items-center flex-wrap gap-3 mb-4">
        <div>
          <h1>Inventory Management</h1>
          <p>Manage your facility's medical supplies.</p>
        </div>

        <button
          className="btn btn-primary"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? 'Close Form' : '+ Add Inventory'}
        </button>
      </div>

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

      {/* Add Inventory Form */}
      {showForm && (
        <div className="card shadow-sm mb-4">
          <div className="card-body">
            <h2 className="card-title mb-4">Add New Inventory Item</h2>

            <form onSubmit={handleSubmit}>
              <div className="row g-3">

                <div className="col-md-6">
                  <label className="form-label">Item Name</label>
                  <input
                    className="form-control"
                    name="name"
                    value={formData.name}
                    onChange={handleChange}
                    required
                  />
                </div>

                <div className="col-md-6">
                  <label className="form-label">Category</label>
                  <select
                    className="form-select"
                    name="category"
                    value={formData.category}
                    onChange={handleChange}
                  >
                    <option value="medication">Medication</option>
                    <option value="equipment">Medical Equipment</option>
                    <option value="protective">Protective Equipment</option>
                    <option value="supplies">Medical Supplies</option>
                    <option value="other">Other</option>
                  </select>
                </div>

                <div className="col-12">
                  <label className="form-label">Description</label>
                  <textarea
                    className="form-control"
                    name="description"
                    rows="3"
                    value={formData.description}
                    onChange={handleChange}
                  />
                </div>

                <div className="col-md-6">
                  <label className="form-label">Quantity</label>
                  <input
                    className="form-control"
                    type="number"
                    name="quantity"
                    min="0"
                    value={formData.quantity}
                    onChange={handleChange}
                    required
                  />
                </div>

                <div className="col-md-6">
                  <label className="form-label">Unit</label>
                  <input
                    className="form-control"
                    name="unit"
                    placeholder="e.g. pieces, boxes, pairs"
                    value={formData.unit}
                    onChange={handleChange}
                    required
                  />
                </div>

                <div className="col-md-6">
                  <label className="form-label">Minimum Stock Level</label>
                  <input
                    className="form-control"
                    type="number"
                    name="minimum_stock_level"
                    min="0"
                    value={formData.minimum_stock_level}
                    onChange={handleChange}
                    required
                  />
                </div>

                <div className="col-md-6">
                  <label className="form-label">Batch Number</label>
                  <input
                    className="form-control"
                    name="batch_number"
                    value={formData.batch_number}
                    onChange={handleChange}
                  />
                </div>

                <div className="col-md-6">
                  <label className="form-label">Expiry Date (optional)</label>
                  <input
                    className="form-control"
                    type="date"
                    name="expiry_date"
                    value={formData.expiry_date}
                    onChange={handleChange}
                  />
                </div>

                <div className="col-12">
                  <button type="submit" className="btn btn-primary">
                    Save Inventory Item
                  </button>
                </div>

              </div>
            </form>
          </div>
        </div>
      )}

      {/* Inventory Table */}
      <div className="card shadow-sm">
        <div className="card-body">
          <h2 className="card-title mb-4">Available Inventory</h2>

          {inventory.length === 0 ? (
            <p className="text-muted">No inventory items found.</p>
          ) : (
            <div className="table-responsive">
              <table className="table table-hover table-bordered align-middle mb-0">
                <thead className="table-light">
                  <tr>
                    <th>Item</th>
                    <th>Category</th>
                    <th>Quantity</th>
                    <th>Minimum Level</th>
                    <th>Status</th>
                  </tr>
                </thead>

                <tbody>
                  {inventory.map((item) => (
                    <tr key={item.id}>
                      <td className="fw-semibold">{item.name}</td>
                      <td>{item.category}</td>
                      <td>{item.quantity} {item.unit}</td>
                      <td>{item.minimum_stock_level}</td>
                      <td>
                        {item.is_low_stock ? (
                          <span className="badge text-bg-danger">
                            Low Stock
                          </span>
                        ) : item.quantity >= item.minimum_stock_level * 2 ? (
                          <span className="badge text-bg-success">
                            Surplus
                          </span>
                        ) : (
                          <span className="badge text-bg-primary">
                            Normal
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

export default Inventory
