
import { useEffect, useState } from 'react'
import {
  getEvents,
  searchEvents,
  registerUser,
  loginUser,
  saveToken,
  logoutUser,
  bookEvent,
  getMyBookings,
  cancelBooking,
   getMyProfile
} from './api'
import './App.css'

function App() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [showAuth, setShowAuth] = useState(false)
  const [authMode, setAuthMode] = useState('login')
 const [user, setUser] = useState(null)
  const [authError, setAuthError] = useState('')
  const [authMessage, setAuthMessage] = useState('')
  const [authLoading, setAuthLoading] = useState(false)

  const [selectedEvent, setSelectedEvent] = useState(null)
  const [ticketCount, setTicketCount] = useState(1)
  const [bookingMessage, setBookingMessage] = useState('')
  const [bookingError, setBookingError] = useState('')
  const [bookingLoading, setBookingLoading] = useState(false)

  const [bookings, setBookings] = useState([])
  const [bookingsLoading, setBookingsLoading] = useState(false)
  const [bookingsError, setBookingsError] = useState('')
  const [showBookings, setShowBookings] = useState(false)
  const [cancellingBookingId, setCancellingBookingId] = useState(null)
  const [cancellationError, setCancellationError] = useState('')
  const [cancellationMessage, setCancellationMessage] = useState('')

  // Event search filters
  const [filters, setFilters] = useState({
    name: '',
    venue: '',
    category: '',
    start_date: '',
    end_date: '',
    min_price: '',
    max_price: ''
  })

  const [searchLoading, setSearchLoading] = useState(false)
  const [searchError, setSearchError] = useState('')

  // Register user
  async function handleRegister(userData) {
    try {
      setAuthError('')
      setAuthLoading(true)

      const result = await registerUser(userData)

      setAuthMessage(
        result.message || 'Registration successful! Please log in.'
      )
      setAuthMode('login')
    } catch (err) {
      setAuthError(err.message || 'Registration failed. Please try again.')
    } finally {
      setAuthLoading(false)
    }
  }

  // Login user
  
  // Login user
  async function handleLogin(userData) {
    try {
      setAuthError('')
      setAuthLoading(true)

      const result = await loginUser(userData)

      if (!result.access_token) {
        throw new Error('Login failed. Please check your credentials.')
      }

      await saveToken(result.access_token)

      const profile = await getMyProfile(result.access_token)

      setUser(profile)
      setShowAuth(false)
      setAuthMessage('Login successful!')
    } catch (err) {
      setAuthError(err.message || 'Login failed. Please try again.')
    } finally {
      setAuthLoading(false)
    }
  }


  // Logout user
  
  // Logout user
  function handleLogout() {
    logoutUser()
    setUser(null)
    setBookings([])
    setShowBookings(false)
    setShowAuth(false)
    setAuthMessage('Logged out successfully.')
  }


  // Fetch user's bookings
  async function handleViewBookings() {
    setShowBookings(true)

    try {
      setBookingsLoading(true)
      setBookingsError('')

      const token = localStorage.getItem('token')
      const data = await getMyBookings(token)

      setBookings(data)
    } catch (err) {
      setBookingsError(err.message)
    } finally {
      setBookingsLoading(false)
    }
  }
// Cancel a booking
async function handleCancelBooking(bookingId) {
  const confirmed = window.confirm(
    'Are you sure you want to cancel this booking?'
  )

  if (!confirmed) return

  try {
    setCancellingBookingId(bookingId)
    setCancellationError('')
    setCancellationMessage('')

    const token = localStorage.getItem('token')

    await cancelBooking(bookingId)

    // Refresh bookings after cancellation
    const updatedBookings = await getMyBookings(token)
    setBookings(updatedBookings)

    // Refresh events to show restored seats
    const updatedEvents = await getEvents()
    setEvents(updatedEvents)

    setCancellationMessage(
      `Booking #${bookingId} cancelled successfully.`
    )
  } catch (err) {
    setCancellationError(
      err.message || 'Unable to cancel booking.'
    )
  } finally {
    setCancellingBookingId(null)
  }
}
  // Update search filter values
  function handleFilterChange(event) {
    const { name, value } = event.target

    setFilters(previous => ({
      ...previous,
      [name]: value
    }))
  }

  // Search events
  async function handleSearch(event) {
    event.preventDefault()

    if (
      filters.min_price !== '' &&
      filters.max_price !== '' &&
      Number(filters.min_price) > Number(filters.max_price)
    ) {
      setSearchError('Minimum price cannot be greater than maximum price.')
      return
    }

    if (
      filters.start_date &&
      filters.end_date &&
      filters.start_date > filters.end_date
    ) {
      setSearchError('Start date cannot be after the end date.')
      return
    }

    try {
      setSearchLoading(true)
      setSearchError('')

      const searchFilters = {
        ...filters,
        start_date: filters.start_date
          ? `${filters.start_date}T00:00:00`
          : '',
        end_date: filters.end_date
          ? `${filters.end_date}T23:59:59`
          : ''
      }

      const data = await searchEvents(searchFilters)
      setEvents(data)
    } catch (err) {
      setSearchError(err.message || 'Unable to search events.')
    } finally {
      setSearchLoading(false)
    }
  }

  // Clear all filters
  async function handleClearFilters() {
    setFilters({
      name: '',
      venue: '',
      category: '',
      start_date: '',
      end_date: '',
      min_price: '',
      max_price: ''
    })

    try {
      setSearchLoading(true)
      setSearchError('')
      const data = await getEvents()
      setEvents(data)
    } catch (err) {
      setSearchError(err.message)
    } finally {
      setSearchLoading(false)
    }
  }

  // Book event
  async function handleBooking(event) {
    event.preventDefault()

    try {
      setBookingLoading(true)
      setBookingError('')
      setBookingMessage('')

      const token = localStorage.getItem('token')

      const result = await bookEvent(
        selectedEvent.id,
        ticketCount,
        token
      )

      setBookingMessage(
        `Booking successful! Booking ID: ${result.id}. Total: ₹${result.total_price}`
      )

      setSelectedEvent(null)
      setTicketCount(1)

      const updatedEvents = await getEvents()
      setEvents(updatedEvents)

      if (showBookings) {
        const updatedBookings = await getMyBookings(token)
        setBookings(updatedBookings)
      }
    } catch (err) {
      setBookingError(err.message)
    } finally {
      setBookingLoading(false)
    }
  }

  // Authentication form
  async function handleAuthSubmit(event) {
    event.preventDefault()

    const formData = new FormData(event.currentTarget)

    const userData = {
      email: formData.get('email')?.trim(),
      password: formData.get('password')
    }

    if (authMode === 'register') {
      userData.name = formData.get('name')?.trim()
      await handleRegister(userData)
    } else {
      await handleLogin(userData)
    }
  }

  // Fetch events when app loads
  
  // Fetch events and verify login when app loads
  useEffect(() => {
    async function initializeApp() {
      try {
        const data = await getEvents()
        setEvents(data)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }

      const token = localStorage.getItem('token')

      if (token) {
        try {
          const profile = await getMyProfile(token)
          setUser(profile)
        } catch (err) {
          logoutUser()
          setUser(null)
        }
      }
    }

    initializeApp()
  }, [])


  return (
    <div className="app">

      {/* Navigation */}
      <nav className="navbar">
        <h2
          className="logo"
          onClick={() => setShowBookings(false)}
          style={{ cursor: 'pointer' }}
        >
          Eventora<span>.</span>
        </h2>

        {!showBookings && (
          <div className="nav-links">
            <a href="#home">Home</a>
            <a href="#events">Explore Events</a>
            <a href="#about">About</a>
          </div>
        )}

        <div className="nav-buttons">
          
{user ? (
  <>
    <span className="welcome-user">
      Welcome, {user.name}
    </span>

    {user.role === 'admin' && (
      <span className="admin-badge">Admin</span>
    )}

    {user.role !== 'admin' && (
      <button className="login-btn" onClick={handleViewBookings}>
        My Bookings
      </button>
    )}

    <button className="login-btn" onClick={handleLogout}>
      Logout
    </button>
  </>
) : (

            <>
              <button
                className="login-btn"
                onClick={() => {
                  setAuthMode('login')
                  setAuthError('')
                  setAuthMessage('')
                  setShowAuth(true)
                }}
              >
                Login
              </button>

              <button
                className="signup-btn"
                onClick={() => {
                  setAuthMode('register')
                  setAuthError('')
                  setAuthMessage('')
                  setShowAuth(true)
                }}
              >
                Sign Up
              </button>
            </>
          )}
        </div>
      </nav>

      {/* Separate My Bookings Page */}
      {showBookings ? (
        <main className="bookings-page">
          <button
            className="back-home-btn"
            onClick={() => setShowBookings(false)}
          >
            ← Back to Home
          </button>

          <section className="bookings-section">
            <p className="eyebrow">YOUR TICKETS</p>
            <h1>My Bookings</h1>

            <p className="section-description">
              All your memorable experiences, in one place.
            </p>

            {bookingsLoading && <p>Loading your bookings...</p>}

            {bookingsError && (
              <p className="auth-error">{bookingsError}</p>
            )}
{cancellationError && (
  <p className="auth-error">{cancellationError}</p>
)}

{cancellationMessage && (
  <p className="auth-message">{cancellationMessage}</p>
)}
            {!bookingsLoading &&
              !bookingsError &&
              bookings.length === 0 && (
                <div className="empty-events">
                  <span>✦</span>
                  <h3>No bookings yet!</h3>
                  <p>Explore events and book your first ticket.</p>

                  <button
                    className="explore-btn"
                    onClick={() => setShowBookings(false)}
                  >
                    Explore Events
                  </button>
                </div>
              )}

            {!bookingsLoading &&
              !bookingsError &&
              bookings.length > 0 && (
                <div className="bookings-grid">
                  {bookings.map((booking) => {
                    const event = events.find(
                      item => item.id === booking.event_id
                    )

                    return (
                      <div className="booking-card" key={booking.id}>
                        <div className="booking-card-header">
                          <span className="booking-label">
                            EVENTORA TICKET
                          </span>

                          <span className={`booking-status ${booking.status}`}>
                            {booking.status}
                          </span>
                        </div>

                        <h2>
                          {event?.name || `Event #${booking.event_id}`}
                        </h2>

                        <p className="booking-id">
                          Booking ID: #{booking.id}
                        </p>

                        <div className="booking-info">
                          <p>🎟️ <strong>Tickets:</strong> {booking.ticket_count}</p>
                          <p>💰 <strong>Total:</strong> ₹{booking.total_price}</p>

                          <p>
                            📅 <strong>Booked on:</strong>{' '}
                            {new Date(booking.booking_time).toLocaleString()}
                          </p>

                          {event && (
                            <>
                              <p>📍 <strong>Venue:</strong> {event.venue}</p>
                              <p>
                                🗓️ <strong>Event date:</strong>{' '}
                                {new Date(event.date_time).toLocaleString()}
                              </p>
                            </>
                          )}
                        </div>

                        <div className="ticket-footer">
  <span>Thank you for booking with Eventora!</span>
  <span>#{booking.id}</span>
</div>

{booking.status.toLowerCase() === 'confirmed' && (
  <button
    className="cancel-booking-btn"
    onClick={() => handleCancelBooking(booking.id)}
    disabled={cancellingBookingId === booking.id}
  >
    {cancellingBookingId === booking.id
      ? 'Cancelling...'
      : 'Cancel Booking'}
  </button>
)}
                      </div>
                    )
                  })}
                </div>
              )}
          </section>
        </main>
      ) : (
        <main>

          {/* Hero Section */}
          <section className="hero" id="home">
            <div className="hero-content">
              <p className="eyebrow">DISCOVER EXPERIENCES</p>

              <h1>
                Moments worth
                <br />
                <span>remembering.</span>
              </h1>

              <p className="hero-description">
                Discover exciting events, connect with people,
                and create unforgettable memories.
              </p>

              <button
                className="explore-btn"
                onClick={() =>
                  document.getElementById('events')?.scrollIntoView({
                    behavior: 'smooth'
                  })
                }
              >
                Explore Events →
              </button>
            </div>

            <div className="hero-decoration">
              <div className="decoration-circle">
                <span>✦</span>
              </div>
              <p>Find your next experience.</p>
            </div>
          </section>

          {/* Events Section */}
          <section className="events-section" id="events">
            <p className="eyebrow">WHAT'S HAPPENING</p>
            <h2>Explore Events</h2>

            <p className="section-description">
              Find something exciting to be part of.
            </p>

            {/* Event Search and Filters */}
            <form className="event-search-form" onSubmit={handleSearch}>
              <div className="search-fields">
                <input
                  type="text"
                  name="name"
                  placeholder="Search event name..."
                  value={filters.name}
                  onChange={handleFilterChange}
                />

                <input
                  type="text"
                  name="venue"
                  placeholder="Search venue..."
                  value={filters.venue}
                  onChange={handleFilterChange}
                />

                <select
                  name="category"
                  value={filters.category}
                  onChange={handleFilterChange}
                >
                  <option value="">All Categories</option>
                  <option value="Technology">Technology</option>
                  <option value="Music">Music</option>
                  <option value="Food">Food</option>
                  <option value="Sports">Sports</option>
                  <option value="Education">Education</option>
                  <option value="Art">Art</option>
                </select>

                <input
                  type="date"
                  name="start_date"
                  aria-label="Start date"
                  value={filters.start_date}
                  onChange={handleFilterChange}
                />

                <input
                  type="date"
                  name="end_date"
                  aria-label="End date"
                  value={filters.end_date}
                  onChange={handleFilterChange}
                />

                <input
                  type="number"
                  name="min_price"
                  placeholder="Minimum price ₹"
                  min="0"
                  value={filters.min_price}
                  onChange={handleFilterChange}
                />

                <input
                  type="number"
                  name="max_price"
                  placeholder="Maximum price ₹"
                  min="0"
                  value={filters.max_price}
                  onChange={handleFilterChange}
                />
              </div>

              <div className="search-actions">
                <button
                  type="submit"
                  className="search-btn"
                  disabled={searchLoading}
                >
                  {searchLoading ? 'Searching...' : 'Search Events'}
                </button>

                <button
                  type="button"
                  className="clear-filter-btn"
                  onClick={handleClearFilters}
                  disabled={searchLoading}
                >
                  Clear Filters
                </button>
              </div>
            </form>

            {searchError && (
              <p className="search-error">{searchError}</p>
            )}

            {loading && <p>Loading events...</p>}
            {error && <p>{error}</p>}

            {!loading && !searchLoading && !error && events.length === 0 && (
              <div className="empty-events">
                <span>✦</span>
                <h3>No events found!</h3>
                <p>Try changing your search or filters.</p>
              </div>
            )}


<div className="events-grid">
  {events.map((event) => (
    <div className="event-card" key={event.id}>
      <div className="event-image">
        <img
          src={
            event.category.toLowerCase().includes('music')
              ? 'https://images.unsplash.com/photo-1459749411175-04bf5292ceea?w=800'
              : event.category.toLowerCase().includes('technology')
                ? 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800'
                : event.category.toLowerCase().includes('food')
                  ? 'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800'
                  : event.category.toLowerCase().includes('sports')
                    ? 'https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=800'
                    : 'https://images.unsplash.com/photo-1511578314322-379afb476865?w=800'
          }
          alt={event.name}
        />
        <p>{event.category}</p>
      </div>


                  <div className="event-details">
                    <h3>{event.name}</h3>

                    <p>
                      📅 {new Date(event.date_time).toLocaleString()}
                    </p>

                    <p>📍 {event.venue}</p>

                    <div className="event-footer">
                      <strong>₹{event.ticket_price}</strong>

                      <button
                        className="book-btn"
                        onClick={() => {
                          if (!user) {
  setAuthMode('login')
  setAuthError('')
  setShowAuth(true)
  return
}

if (user.role === 'admin') {
  setBookingError('Admin accounts cannot book tickets.')
  return
}
                          setSelectedEvent(event)
                          setTicketCount(1)
                          setBookingError('')
                          setBookingMessage('')
                        }}
                      >
                        Book Now
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </section>


<section className="about-section" id="about">
  <div className="about-content">
    <p className="eyebrow">ABOUT EVENTORA</p>
    <h2>Making Every Event Memorable</h2>

    <p>
      Eventora makes discovering and booking events simple.
      Explore exciting experiences, find events you love,
      and book your tickets with just a few clicks.
    </p>

    <p>
      From music festivals to technology conferences and
      food experiences, your next memorable moment starts here.
    </p>

    <div className="contact-details">
      <h3>Get in Touch</h3>
      <p><strong>Email:</strong> contact@eventora.in</p>
      <p><strong>Address:</strong> Koramangala, Bengaluru,
        Karnataka – 560034</p>
    </div>
  </div>
</section>
        </main>
      )}

      {/* Authentication Modal */}
      {showAuth && (
        <div className="auth-overlay">
          <div className="auth-modal">
            <button
              type="button"
              className="auth-close"
              onClick={() => {
                setShowAuth(false)
                setAuthError('')
              }}
            >
              ✕
            </button>

            <h2>
              {authMode === 'login'
                ? 'Welcome Back!'
                : 'Create Your Account'}
            </h2>

            <p>
              {authMode === 'login'
                ? 'Login to explore and book events.'
                : 'Join Eventora and discover exciting events.'}
            </p>

            <form onSubmit={handleAuthSubmit}>
              {authMode === 'register' && (
                <input
                  type="text"
                  name="name"
                  placeholder="Your Name"
                  minLength={2}
                  required
                />
              )}

              <input
                type="email"
                name="email"
                placeholder="Email Address"
                autoComplete="email"
                required
              />

              <input
                type="password"
                name="password"
                placeholder="Password"
                autoComplete={
                  authMode === 'login'
                    ? 'current-password'
                    : 'new-password'
                }
                minLength={authMode === 'register' ? 8 : undefined}
                required
              />

              {authError && (
                <p className="auth-error">{authError}</p>
              )}

              <button
                type="submit"
                className="auth-submit"
                disabled={authLoading}
              >
                {authLoading
                  ? 'Please wait...'
                  : authMode === 'login'
                    ? 'Login'
                    : 'Sign Up'}
              </button>
            </form>

            <p className="auth-switch">
              {authMode === 'login'
                ? "Don't have an account?"
                : 'Already have an account?'}

              <button
                type="button"
                onClick={() => {
                  setAuthMode(
                    authMode === 'login' ? 'register' : 'login'
                  )
                  setAuthError('')
                }}
              >
                {authMode === 'login' ? 'Sign Up' : 'Login'}
              </button>
            </p>
          </div>
        </div>
      )}

      {/* Booking Modal */}
      {selectedEvent && (
        <div className="auth-overlay">
          <div className="auth-modal">
            <button
              type="button"
              className="auth-close"
              onClick={() => {
                setSelectedEvent(null)
                setBookingError('')
              }}
            >
              ✕
            </button>

            <h2>Book Your Tickets</h2>

            <p>{selectedEvent.name}</p>
            <p>📍 {selectedEvent.venue}</p>
            <p>Ticket price: ₹{selectedEvent.ticket_price}</p>
            <p>Available seats: {selectedEvent.seats_available}</p>

            <form onSubmit={handleBooking}>
              <label htmlFor="ticketCount">
                Number of tickets
              </label>

              <input
                id="ticketCount"
                type="number"
                min="1"
                max={selectedEvent.seats_available}
                value={ticketCount}
                onChange={(e) => setTicketCount(Number(e.target.value))}
                required
              />

              <p>
                Total amount: ₹
                {selectedEvent.ticket_price * ticketCount}
              </p>

              {bookingError && (
                <p className="auth-error">{bookingError}</p>
              )}

              <button
                type="submit"
                className="auth-submit"
                disabled={
                  bookingLoading ||
                  ticketCount < 1 ||
                  ticketCount > selectedEvent.seats_available
                }
              >
                {bookingLoading ? 'Booking...' : 'Confirm Booking'}
              </button>
            </form>
          </div>
        </div>
      )}

      {authMessage && <p className="auth-message">{authMessage}</p>}
      {bookingError && !selectedEvent && (
  <p className="auth-error">{bookingError}</p>
)}
      {bookingMessage && <p className="auth-message">{bookingMessage}</p>}
    </div>
  )
}

export default App
