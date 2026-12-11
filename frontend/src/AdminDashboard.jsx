
import { useState } from 'react'

const emptyForm = {
  event_code: '',
  name: '',
  category: '',
  location: '',
  date: '',
  time: '09:00',
  price: '',
  available_tickets: ''
}

function AdminDashboard({
  token,
  events = [],
  onEventsChanged
}) {
  const [form, setForm] = useState({ ...emptyForm })
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(false)

  function handleChange(e) {
    const { name, value } = e.target

    setForm(previous => ({
      ...previous,
      [name]: value
    }))
  }

  function handleEdit(event) {
    setEditingId(event.id)

    setForm({
      event_code: event.event_code,
      name: event.name,
      category: event.category,
      location: event.location,
      date: event.date,
      time: event.time || '09:00',
      price: event.price,
      available_tickets: event.available_tickets
    })

    setError('')
    setSuccess('')

    window.scrollTo({
      top: 0,
      behavior: 'smooth'
    })
  }

  function cancelEdit() {
    setEditingId(null)
    setForm({ ...emptyForm })
    setError('')
    setSuccess('')
  }

  async function handleDelete(event) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${event.name}"?`
    )

    if (!confirmed) return

    setError('')
    setSuccess('')
    setLoading(true)

    try {
      const response = await fetch(
        `/api/events/${event.id}`,
        {
          method: 'DELETE',
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      )

      if (!response.ok) {
        const data = await response.json()

        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to delete event.'
        )
      }

      if (editingId === event.id) {
        setEditingId(null)
        setForm({ ...emptyForm })
      }

      setSuccess('Event deleted successfully!')
      await onEventsChanged()

    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)

      window.scrollTo({
        top: 0,
        behavior: 'smooth'
      })
    }
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setSuccess('')
    setLoading(true)

    const isEditing = editingId !== null

    const endpoint = isEditing
      ? `/api/events/${editingId}`
      : '/api/events'

    try {
      const response = await fetch(endpoint, {
        method: isEditing ? 'PUT' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          event_code: form.event_code.trim(),
          name: form.name.trim(),
          category: form.category.trim(),
          location: form.location.trim(),
          date: form.date,
          time: form.time,
          price: Number(form.price),
          available_tickets: Number(form.available_tickets)
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Please check the event details.'
        )
      }

      setSuccess(
        isEditing
          ? 'Event updated successfully!'
          : 'Event added successfully!'
      )

      setForm({ ...emptyForm })
      setEditingId(null)
      await onEventsChanged()

    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="admin-dashboard">
      <h2>Admin Dashboard</h2>
      <p>Create and manage your events.</p>

      <div className="admin-form-card">
        <h3>
          {editingId !== null
            ? 'Edit Event'
            : 'Add New Event'}
        </h3>

        <form onSubmit={handleSubmit}>
          <fieldset
            disabled={loading}
            style={{
              border: 0,
              padding: 0,
              margin: 0
            }}
          >
            <div className="admin-form-grid">

              <div>
                <label htmlFor="event_code">
                  Event Code
                </label>
                <input
                  id="event_code"
                  name="event_code"
                  placeholder="EVT004"
                  value={form.event_code}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="name">
                  Event Name
                </label>
                <input
                  id="name"
                  name="name"
                  value={form.name}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="category">
                  Category
                </label>
                <input
                  id="category"
                  name="category"
                  value={form.category}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="location">
                  Location
                </label>
                <input
                  id="location"
                  name="location"
                  value={form.location}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="date">
                  Event Date
                </label>
                <input
                  id="date"
                  name="date"
                  type="date"
                  value={form.date}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="time">
                  Event Time
                </label>
                <input
                  id="time"
                  name="time"
                  type="time"
                  value={form.time}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="price">
                  Ticket Price (₹)
                </label>
                <input
                  id="price"
                  name="price"
                  type="number"
                  min="0"
                  step="0.01"
                  value={form.price}
                  onChange={handleChange}
                  required
                />
              </div>

              <div>
                <label htmlFor="available_tickets">
                  Available Tickets
                </label>
                <input
                  id="available_tickets"
                  name="available_tickets"
                  type="number"
                  min="0"
                  step="1"
                  value={form.available_tickets}
                  onChange={handleChange}
                  required
                />
              </div>

            </div>

            {error && (
              <p className="error">{error}</p>
            )}

            {success && (
              <p className="success">{success}</p>
            )}

            <div className="admin-actions">
              <button type="submit" disabled={loading}>
                {loading
                  ? 'Please wait...'
                  : editingId !== null
                    ? 'Update Event'
                    : 'Add Event'}
              </button>

              {editingId !== null && (
                <button
                  type="button"
                  className="cancel-button"
                  onClick={cancelEdit}
                >
                  Cancel
                </button>
              )}
            </div>

          </fieldset>
        </form>
      </div>

      <section className="manage-events">
        <h2>Manage Events</h2>

        {events.length === 0 && (
          <p>No events available.</p>
        )}

        <div className="event-grid">
          {events.map(event => (
            <div className="event-card" key={event.id}>
              <span className="category">
                {event.category}
              </span>

              <h3>{event.name}</h3>

              <p>Event code: {event.event_code}</p>
              <p>Location: {event.location}</p>
              <p>Date: {event.date}</p>
              <p>Time: {event.time}</p>
              <p>Price: ₹{event.price}</p>
              <p>Available tickets: {event.available_tickets}</p>

              <button
                disabled={loading}
                onClick={() => handleEdit(event)}
              >
                Edit Event
              </button>

              <button
                className="delete-button"
                disabled={loading}
                onClick={() => handleDelete(event)}
              >
                Delete Event
              </button>
            </div>
          ))}
        </div>
      </section>
    </main>
  )
}

export default AdminDashboard
