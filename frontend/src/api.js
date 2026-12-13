
const API_BASE_URL = 'https://eventora-backend-6suc.onrender.com'

function getErrorMessage(data, fallback) {
  const detail = data?.detail

  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    return detail
      .map(item => item.msg || 'Invalid input')
      .join(', ')
  }

  if (detail && typeof detail === 'object') {
    return detail.message || detail.msg || fallback
  }

  return data?.message || fallback
}

// Get all upcoming events
export async function getEvents() {
  const response = await fetch(`${API_BASE_URL}/api/events`)

  if (!response.ok) {
    throw new Error('Failed to fetch events')
  }

  return response.json()
}

// Search and filter events
export async function searchEvents(filters = {}) {
  const params = new URLSearchParams()

  Object.entries(filters).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) {
      params.append(key, value)
    }
  })

  const response = await fetch(
    `${API_BASE_URL}/api/events/search?${params.toString()}`
  )

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Failed to search events.'))
  }

  return data
}

// Register user
export async function registerUser(userData) {
  const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(userData)
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Registration failed.'))
  }

  return data
}

// Login user
export async function loginUser(userData) {
  const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(userData)
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Login failed. Please try again.'))
  }

  return data
}

// Save login token
export async function saveToken(token) {
  localStorage.setItem('token', token)
}

// Logout user
export function logoutUser() {
  localStorage.removeItem('token')
}

// Book event
export async function bookEvent(eventId, ticketCount, token) {
  const response = await fetch(
    `${API_BASE_URL}/api/events/${eventId}/book`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify({
        ticket_count: Number(ticketCount)
      })
    }
  )

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Booking failed. Please try again.'))
  }

  return data
}

// Get user's bookings
export async function getMyBookings(token) {
  const response = await fetch(`${API_BASE_URL}/api/bookings/me`, {
    method: 'GET',
    headers: {
      Authorization: `Bearer ${token}`
    }
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Failed to fetch bookings.'))
  }

  return data
}
export async function cancelBooking(bookingId) {
  const token = localStorage.getItem('token')

  const response = await fetch(
    `${API_BASE_URL}/api/bookings/${bookingId}/cancel`,
    {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
    }
  )

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Failed to cancel booking.'))
  }

  return data
}

// Get currently logged-in user's profile
export async function getMyProfile(token) {
  const response = await fetch(`${API_BASE_URL}/api/auth/me`, {
    method: 'GET',
    headers: {
      Authorization: `Bearer ${token}`
    }
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(getErrorMessage(data, 'Failed to fetch user profile.'))
  }

  return data
}
