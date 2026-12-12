import { useEffect, useState } from 'react'
import Auth from './Auth'
import Booking from './Booking'
import MyBookings from './MyBookings.jsx'
import AdminDashboard from './AdminDashboard'
import './App.css'

const emptyFilters = {
  name: '',
  venue: '',
  category: '',
  start_date: '',
  end_date: '',
  min_price: '',
  max_price: ''
}

function hasEventStarted(event, now = Date.now()) {
  const eventStart = new Date(
    `${event.date}T${event.time}:00+05:30`
  ).getTime()

  return !Number.isFinite(eventStart) || eventStart <= now
}

function App() {
  const [events, setEvents] = useState([])
  const [currentTime, setCurrentTime] = useState(Date.now)
  const [adminEvents, setAdminEvents] = useState([])
  const [adminError, setAdminError] = useState('')
  const [adminLoading, setAdminLoading] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [filters, setFilters] = useState({...emptyFilters})
  const [appliedFilters, setAppliedFilters] = useState({...emptyFilters})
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
      setAuthMode('')
      setPage('events')
      setFilters({...emptyFilters})
      setAppliedFilters({...emptyFilters})
      await loadEvents(emptyFilters, accessToken)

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
    setAdminEvents([])
    setAdminError('')
    setAdminLoading(false)
    setPage('events')
    setAuthError('')
    setFilters({...emptyFilters})
    setAppliedFilters({...emptyFilters})
    setEvents([])
    setError('')
    setLoading(false)
  }

  function handleBookNow(event) {
    if (
      hasEventStarted(event) ||
      event.available_tickets === 0
    ) {
      return
    }

    if (!token) {
      setAuthMode('login')
      return
    }

    setSelectedEvent(event)
  }

  async function loadEvents(searchFilters = emptyFilters, accessToken = token) {
    if (!accessToken) return
    setLoading(true)
    setError('')

    try {
      const params = new URLSearchParams()

      Object.entries(searchFilters).forEach(([key, value]) => {
        if (String(value).trim() !== '') {
          params.set(key, String(value).trim())
        }
      })

      const endpoint = params.toString()
        ? `/api/events/search?${params.toString()}`
        : '/api/events'

      const response = await fetch(endpoint, {
        headers: { Authorization: `Bearer ${accessToken}` }
      })
      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to load events.'
        )
      }

      setEvents(data)

    } catch (err) {
      setError(err.message)
      setEvents([])

    } finally {
      setLoading(false)
    }
  }

  function handleFilterChange(e) {
    const { name, value } = e.target

    setFilters(previous => ({
      ...previous,
      [name]: value
    }))
  }

  async function handleSearch(e) {
    e.preventDefault()
    setError('')

    if (
      filters.start_date &&
      filters.end_date &&
      filters.start_date > filters.end_date
    ) {
      setError('Start date cannot be after end date.')
      return
    }

    if (
      filters.min_price !== '' &&
      filters.max_price !== '' &&
      Number(filters.min_price) > Number(filters.max_price)
    ) {
      setError('Minimum price cannot exceed maximum price.')
      return
    }

    setAppliedFilters({...filters})
    await loadEvents(filters)
  }

  function clearFilters() {
    setFilters({...emptyFilters})
    setAppliedFilters({...emptyFilters})
    loadEvents(emptyFilters)
  }

  async function loadAdminEvents(accessToken) {
    setAdminLoading(true)
    setAdminError('')

    try {
      const response = await fetch('/api/admin/events', {
        headers: {
          Authorization: `Bearer ${accessToken}`
        }
      })

      if (!response.ok) {
        throw new Error(
          'Unable to load administrator events.'
        )
      }

      const data = await response.json()
      setAdminEvents(data)

    } catch (err) {
      setAdminEvents([])
      setAdminError(err.message)

    } finally {
      setAdminLoading(false)
    }
  }

  async function handleAdminDashboard() {
    setPage('admin')
    await loadAdminEvents(token)
  }

  async function handleEventsChanged() {
    await Promise.all([
      loadEvents(appliedFilters),
      loadAdminEvents(token)
    ])
  }

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(Date.now())
    }, 1000)

    return () => clearInterval(timer)
  }, [])

  return (
    <div className="app min-h-screen bg-slate-50 text-slate-800">
      <header>
        <h1>EventHub</h1>

        <nav>
          {token && user ? (
            <>
              <span className="welcome-user">
                Hi, {user.name}
              </span>

              <button onClick={() => {
                setPage('events')
                loadEvents(appliedFilters)
              }}>
                Events
              </button>

              <button onClick={() => setPage('bookings')}>
                My Bookings
              </button>

              {user.role === 'admin' && (
                <button onClick={handleAdminDashboard}>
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

      {!token || !user ? (
        <main>
          <section className="mx-auto max-w-3xl py-20 text-center">
            <h2>Discover Amazing Events</h2>
            <p className="mb-6">Log in or create an account to explore events.</p>
            <div className="flex flex-wrap justify-center gap-4">
              <button onClick={() => setAuthMode('login')}>Login</button>
              <button onClick={() => setAuthMode('register')}>Create Account</button>
            </div>
          </section>
        </main>
      ) : page === 'admin' && user?.role === 'admin' ? (
        <>
          {adminLoading && (
            <p>Loading administrator events...</p>
          )}

          {adminError && (
            <p className="error">{adminError}</p>
          )}

          <AdminDashboard
            token={token}
            events={adminEvents}
            onEventsChanged={handleEventsChanged}
          />
        </>
      ) : page === 'bookings' && token ? (
        <MyBookings
          token={token}
          onClose={() => {
            setPage('events')
            loadEvents(appliedFilters)
          }}
        />
      ) : (
        <main>
          <h2>Discover Amazing Events</h2>

          <p>
            Find your favourite events and book your
            tickets easily.
          </p>

          <form
            className="advanced-search"
            onSubmit={handleSearch}
          >
            <h2>Advanced Search</h2>

            <div className="search-grid">

              <div className="search-field">
                <label htmlFor="search-name">
                  Event Name
                </label>
                <input
                  id="search-name"
                  name="name"
                  type="text"
                  placeholder="Search events..."
                  value={filters.name}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-field">
                <label htmlFor="search-venue">
                  Venue / Location
                </label>
                <input
                  id="search-venue"
                  name="venue"
                  type="text"
                  placeholder="Enter city or venue"
                  value={filters.venue}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-field">
                <label htmlFor="search-category">
                  Category
                </label>
                <input
                  id="search-category"
                  name="category"
                  type="text"
                  placeholder="Music, Technology..."
                  value={filters.category}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-field">
                <label htmlFor="start-date">
                  From Date
                </label>
                <input
                  id="start-date"
                  name="start_date"
                  type="date"
                  value={filters.start_date}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-field">
                <label htmlFor="end-date">
                  To Date
                </label>
                <input
                  id="end-date"
                  name="end_date"
                  type="date"
                  value={filters.end_date}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-field">
                <label htmlFor="min-price">
                  Minimum Price (₹)
                </label>
                <input
                  id="min-price"
                  name="min_price"
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="0"
                  value={filters.min_price}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-field">
                <label htmlFor="max-price">
                  Maximum Price (₹)
                </label>
                <input
                  id="max-price"
                  name="max_price"
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="1000"
                  value={filters.max_price}
                  onChange={handleFilterChange}
                />
              </div>

            </div>

            <div className="search-actions">
              <button type="submit" disabled={loading}>
                {loading ? 'Loading...' : 'Search Events'}
              </button>

              <button
                type="button"
                className="clear-search-button"
                onClick={clearFilters}
                disabled={loading}
              >
                Clear Filters
              </button>
            </div>
          </form>

          <h2>Upcoming Events</h2>

          {loading && <p>Loading events...</p>}

          {error && (
            <p className="error">{error}</p>
          )}

          {!loading && !error && (
            <p className="results-count">
              {events.length} event(s) found
            </p>
          )}

          {!loading && !error && events.length === 0 && (
            <p>No matching events found.</p>
          )}

          <div className="event-grid grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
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

                <h3>₹{event.price}</h3>

                <p>
                  Available tickets: {event.available_tickets}
                </p>

                <button
                  disabled={
                    loading ||
                    hasEventStarted(event, currentTime) ||
                    event.available_tickets === 0
                  }
                  onClick={() => handleBookNow(event)}
                >
                  {hasEventStarted(event, currentTime)
                    ? 'Event Started'
                    : event.available_tickets === 0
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

      {selectedEvent && token && (
        <Booking
          event={selectedEvent}
          token={token}
          onClose={() => setSelectedEvent(null)}
          onBooked={() => loadEvents(appliedFilters)}
        />
      )}
    </div>
  )
}

export default App
