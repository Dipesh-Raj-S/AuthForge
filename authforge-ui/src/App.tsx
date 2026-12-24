
import { useState, useEffect } from 'react'
import './App.css'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Consent from './pages/Consent'
function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [csrfToken, setCsrfToken] = useState('')
  const [error, setError] = useState('')//store error messages returned by the backend, such as incorrect email or password.
  const [user, setUser] = useState<{
    email: string
    name: string
  } | null>(null)
  useEffect(() => {
    async function fetchCsrf() {
      try {
        const response = await fetch('http://localhost:8000/csrf', {
          credentials: 'include',
        })

        if (!response.ok) {
          throw new Error('Failed to fetch CSRF token')
        }

        const data = await response.json()
        setCsrfToken(data.csrf)

      } catch (error) {
        console.error(error)
      }
    }

    fetchCsrf()
  }, [])



  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {

    event.preventDefault()

    setError('')
    {/*credentials: 'include' is an option used in the JavaScript Fetch API (fetch()) to tell the browser to send user credentials—such as
   cookies, HTTP authentication headers, and TLS client certificates—with both same-origin and cross-origin HTTP requests.  */}
    {/*backend has a validate_csrf dependency.It compares the token received in this header against the token stored in the session. */ }
    try {
      console.log('CSRF Token:', csrfToken)
      const response = await fetch('http://localhost:8000/login', {
        method: 'POST',

        credentials: 'include',

        headers: {
          'Content-Type': 'application/json',
          'X-CSRF-Token': csrfToken,
        },

        body: JSON.stringify({
          email: email,
          password: password,
        }),
      })

      // fetch automatically follows HTTP redirects.
      // If login resumed an authorization request,
      // navigate the browser to the final URL.
      const data = await response.json()

      if (!response.ok) {
          throw new Error(data.detail || 'Login failed')
      }

      if (data.redirect_url) {
          window.location.assign(data.redirect_url)
          return
      }
      
      //const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed')
      }

      console.log('Login successful:', data)
      // Fetch a fresh CSRF token because login cleared the old session. so in future if ur doing state changing request u need csrf to send it to the backend
      const csrfResponse = await fetch('http://localhost:8000/csrf', {
        credentials: 'include',
      })

      if (!csrfResponse.ok) {
        throw new Error('Could not refresh CSRF token')
      }

      const csrfData = await csrfResponse.json()
      setCsrfToken(csrfData.csrf)

      const profileResponse = await fetch('http://localhost:8000/profile', {
        method: 'GET',
        credentials: 'include',
      })

      if (!profileResponse.ok) {
        throw new Error('Could not fetch user profile')
      }

      const profileData = await profileResponse.json()

      setUser({
        email: profileData.email,
        name: profileData.name,
      })

    } catch (error) {
      if (error instanceof Error) {
        setError(error.message)
      } else {
        setError('Something went wrong')
      }
    }
  }

  async function handleLogout() {
    try {
      const response = await fetch('http://localhost:8000/logout', {
        method: 'POST',
        credentials: 'include',
        headers: {
          'X-CSRF-Token': csrfToken,
        },
      })

      if (!response.ok) {
        throw new Error('Logout failed')
      }

      setUser(null)
      setEmail('')
      setPassword('')
      setError('')

      // Login cleared the previous session, so fetch a fresh CSRF token.
      const csrfResponse = await fetch('http://localhost:8000/csrf', {
        credentials: 'include',
      })

      if (!csrfResponse.ok) {
        throw new Error('Could not refresh CSRF token')
      }

      const csrfData = await csrfResponse.json()
      setCsrfToken(csrfData.csrf)

    } catch (error) {
      setError(error instanceof Error ? error.message : 'Logout failed')
    }
  }



  return (
    <div className="page">
      <div className="login-card">
        {user && (
          <div>
            <h2>Welcome, {user.name}!</h2>
            <p>Email: {user.email}</p>
          </div>
        )}
        {user && (
          <button type="button" onClick={handleLogout}>
            Logout
          </button>
        )}
        <h1>AuthForge</h1>
        <p className="subtitle">Secure identity, simplified.</p>
        <h2>Welcome back</h2>
        <p>Sign in to continue to your account.</p>
        <form onSubmit={handleSubmit}>
          <label htmlFor="email">Email address</label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="you@example.com"
            required
          />

          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter your password"
            required
          />
          {error && <p className="error-message">{error}</p>}
          <button type="submit">Sign in</button>
        </form>
      </div>
    </div>
  )
}
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/consent" element={<Consent />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App