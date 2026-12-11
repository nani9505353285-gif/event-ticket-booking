
import { useEffect, useState } from 'react'
import Auth from './Auth'
import Booking from './Booking'
import MyBookings from './MyBookings'
import AdminDashboard from './AdminDashboard'
import './App.css'

function App() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [authMode, setAuthMode] = useState('')
  const [token, setToken] = useState('')
  const [user, setUser] = useState(null)
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [page, setPage] = useState('events')
  const [authError, setAuthError] = useState('')

  async function handleLogin(accessToken) {
    setAuthError('')

    try {
      const response = await fetch('/api/auth/me', {
        headers: {
          Authorization: `Bearer ${accessToken}`
        }
      })

      if (!response.ok) {
        throw new Error('Unable to load user profile.')
      }

      const data = await response.json()

      setUser(data)
      setToken(accessToken)
    } catch (err) {
      setAuthError(err.message)
      setUser(null)
      setToken('')
    }
  }

  function handleLogout() {
    setToken('')
    setUser(null)
    setSelectedEvent(null)
    setPage('events')
    setAuthError('')
  }

  function handleBookNow(event) {
    if (!token) {
      setAuthMode('login')
      return
    }

    setSelectedEvent(event)
  }

  async function loadEvents() {
    setLoading(true)
    setError('')

    try {
      const response = await fetch('/api/events')

      if (!response.ok) {
        throw new Error('Unable to load events')
      }

      const data = await response.json()
      setEvents(data)
    } catch {
      setError('Unable to load events. Please check the backend.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadEvents()
  }, [])

  const categories = [
    ...new Set(events.map(event => event.category))
  ]

  const filteredEvents = events.filter(event => {
    const matchesSearch = event.name
      .toLowerCase()
      .includes(search.toLowerCase().trim())

    const matchesCategory =
      category === '' || event.category === category

    return matchesSearch && matchesCategory
  })

  return (
    <div className="app">
      <header>
        <h1>EventHub</h1>

        <nav>
          {token && user ? (
            <>
              <span className="welcome-user">
                Hi, {user.name}
              </span>

              <button onClick={() => setPage('events')}>
                Events
              </button>

              <button onClick={() => setPage('bookings')}>
                My Bookings
              </button>

              {user.role === 'admin' && (
                <button onClick={() => setPage('admin')}>
                  Admin Dashboard
                </button>
              )}

              <button onClick={handleLogout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <button onClick={() => setAuthMode('login')}>
                Login
              </button>

              <button onClick={() => setAuthMode('register')}>
                Register
              </button>
            </>
          )}
        </nav>
      </header>

      {authError && (
        <p className="error">{authError}</p>
      )}

      {page === 'admin' && user?.role === 'admin' ? (
        <AdminDashboard
          token={token}
          events={events}
          onEventsChanged={loadEvents}
        />
      ) : page === 'bookings' && token ? (
        <MyBookings
          token={token}
          onClose={() => setPage('events')}
        />
      ) : (
        <main>
          <h2>Discover Amazing Events</h2>

          <p>
            Find your favourite events and book
            your tickets easily.
          </p>

          <div className="filters">
            <input
              type="text"
              placeholder="Search events..."
              aria-label="Search events"
              value={search}
              onChange={e => setSearch(e.target.value)}
            />

            <select
              aria-label="Event category"
              value={category}
              onChange={e => setCategory(e.target.value)}
            >
              <option value="">All Categories</option>

              {categories.map(item => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>

            <button onClick={() => {
              setSearch('')
              setCategory('')
            }}>
              Clear Filters
            </button>
          </div>

          <h2>Upcoming Events</h2>

          {loading && <p>Loading events...</p>}

          {error && <p className="error">{error}</p>}

          {!loading && !error && filteredEvents.length === 0 && (
            <p>No matching events found.</p>
          )}

          <div className="event-grid">
            {filteredEvents.map(event => (
              <div className="event-card" key={event.id}>
                <span className="category">
                  {event.category}
                </span>

                <h3>{event.name}</h3>

                <p>Event code: {event.event_code}</p>
                <p>Location: {event.location}</p>
                <p>Date: {event.date}</p>
<p>Time: {event.time}</p>

                <h3>₹{event.price}</h3>

                <p>
                  Available tickets: {event.available_tickets}
                </p>

                <button
                  disabled={loading || event.available_tickets === 0}
                  onClick={() => handleBookNow(event)}
                >
                  {event.available_tickets === 0
                    ? 'Sold Out'
                    : 'Book Now'}
                </button>
              </div>
            ))}
          </div>
        </main>
      )}

      {authMode && (
        <Auth
          key={authMode}
          mode={authMode}
          onClose={() => setAuthMode('')}
          onLogin={handleLogin}
        />
      )}

      {selectedEvent && (
        <Booking
          event={selectedEvent}
          token={token}
          onClose={() => setSelectedEvent(null)}
          onBooked={loadEvents}
        />
      )}
    </div>
  )
}

export default App
