
import { useState } from 'react'

function Booking({ event, token, onClose, onBooked }) {
  const [quantity, setQuantity] = useState(1)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [loading, setLoading] = useState(false)

  const totalPrice = event.price * quantity

  async function handleBooking(e) {
    e.preventDefault()
    setError('')

    if (loading || success) return

    if (
      !Number.isInteger(quantity) ||
      quantity < 1 ||
      quantity > event.available_tickets
    ) {
      setError('Please select a valid number of tickets.')
      return
    }

    setLoading(true)

    try {
      const response = await fetch('/api/bookings', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          event_id: event.id,
          quantity: quantity
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Booking failed.'
        )
      }

      setSuccess('Booking successful!')
      onBooked()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-overlay">
      <div className="auth-card booking-card">
        <button
          className="close-button"
          aria-label="Close booking"
          onClick={onClose}
          disabled={loading}
        >
          ×
        </button>

        <h2>Book Tickets</h2>

        <h3>{event.name}</h3>
        <p>Location: {event.location}</p>
        <p>Date: {event.date}</p>
<p>Time: {event.time}</p>
        <p>Price per ticket: ₹{event.price}</p>
        <p>Available: {event.available_tickets}</p>

        <form onSubmit={handleBooking}>
          <label htmlFor="quantity">
            Number of tickets
          </label>

          <input
            id="quantity"
            type="number"
            min="1"
            max={event.available_tickets}
            value={quantity}
            onChange={e =>
              setQuantity(Number(e.target.value))
            }
            disabled={loading || Boolean(success)}
            required
          />

          <div className="booking-total">
            Total: ₹{totalPrice.toFixed(2)}
          </div>

          {error && <p className="error">{error}</p>}

          {success && (
            <p className="success">{success}</p>
          )}

          <button
            type="submit"
            disabled={loading || Boolean(success)}
          >
            {loading
              ? 'Booking...'
              : success
                ? 'Booking Confirmed'
                : 'Confirm Booking'}
          </button>
        </form>
      </div>
    </div>
  )
}

export default Booking
