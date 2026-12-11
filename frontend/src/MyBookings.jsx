
import { useEffect, useState } from 'react'

function MyBookings({ token, onClose }) {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    async function loadBookings() {
      try {
        const response = await fetch('/api/bookings', {
          headers: {
            Authorization: `Bearer ${token}`
          },
          signal: controller.signal
        })

        const data = await response.json()

        if (!response.ok) {
          throw new Error(
            typeof data.detail === 'string'
              ? data.detail
              : 'Unable to load bookings.'
          )
        }

        setBookings(data)
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(err.message)
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    loadBookings()

    return () => controller.abort()
  }, [token])

  return (
    <section className="bookings-page">
      <div className="bookings-heading">
        <h2>My Bookings</h2>

        <button onClick={onClose}>
          Back to Events
        </button>
      </div>

      {loading && <p>Loading your bookings...</p>}

      {error && <p className="error">{error}</p>}

      {!loading && !error && bookings.length === 0 && (
        <div className="empty-bookings">
          <h3>No bookings yet</h3>
          <p>Explore events and book your first ticket!</p>

          <button onClick={onClose}>
            Explore Events
          </button>
        </div>
      )}

      <div className="booking-list">
        {bookings.map(booking => (
          <div className="history-card" key={booking.id}>
            <span className="confirmed">
              Confirmed
            </span>

            <h3>{booking.event_name}</h3>

            <p>Booking ID: #{booking.id}</p>
            <p>Event code: {booking.event_code}</p>
            <p>Category: {booking.category}</p>
            <p>Location: {booking.location}</p>
            <p>Event date: {booking.date}</p>
<p>Event time: {booking.time}</p>
            <p>Tickets booked: {booking.quantity}</p>
            <p>Booked on: {booking.booked_at} UTC</p>

            <h3 className="history-total">
              Total: ₹{Number(booking.total_price).toFixed(2)}
            </h3>
          </div>
        ))}
      </div>
    </section>
  )
}

export default MyBookings
