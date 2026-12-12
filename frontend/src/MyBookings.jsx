
import { useEffect, useState } from 'react'

function MyBookings({ token, onClose }) {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [cancellingId, setCancellingId] = useState(null)
  const [currentTime, setCurrentTime] = useState(Date.now)

  useEffect(() => {
    const controller = new AbortController()

    async function loadBookings() {
      try {
        const response = await fetch('/api/bookings/me', {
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

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(Date.now())
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  function canCancel(booking, now = currentTime) {
    const eventStart = new Date(
      `${booking.date}T${booking.time}:00+05:30`
    ).getTime()

    return (
      booking.status === 'confirmed' &&
      Number.isFinite(eventStart) &&
      eventStart > now
    )
  }

  async function handleCancel(booking) {
    if (cancellingId !== null) return

    if (!canCancel(booking, Date.now())) {
      setError('This booking cannot be cancelled.')
      return
    }

    if (!window.confirm(
      `Cancel your booking for "${booking.event_name}"?`
    )) {
      return
    }

    setError('')
    setSuccess('')
    setCancellingId(booking.id)

    try {
      const response = await fetch(
        `/api/bookings/${booking.id}/cancel`,
        {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to cancel booking.'
        )
      }

      setBookings(previous =>
        previous.map(item =>
          item.id === booking.id
            ? {...item, status: 'cancelled'}
            : item
        )
      )

      setSuccess('Booking cancelled successfully!')

    } catch (err) {
      setError(err.message)

    } finally {
      setCancellingId(null)
    }
  }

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
      {success && <p className="success">{success}</p>}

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

            <span className={
              booking.status === 'cancelled'
                ? 'cancelled'
                : 'confirmed'
            }>
              {booking.status === 'cancelled'
                ? 'Cancelled'
                : 'Confirmed'}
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

            {booking.status === 'cancelled' ? (
              <p className="cancelled-message">
                This booking has been cancelled.
              </p>
            ) : canCancel(booking) ? (
              <button
                className="cancel-booking-button"
                disabled={cancellingId !== null}
                onClick={() => handleCancel(booking)}
              >
                {cancellingId === booking.id
                  ? 'Cancelling...'
                  : 'Cancel Booking'}
              </button>
            ) : (
              <p>Cancellation is no longer available.</p>
            )}

          </div>
        ))}
      </div>
    </section>
  )
}

export default MyBookings
