import { createContext, useContext, useEffect, useState } from 'react'
import { api, setAuthToken } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const storedToken = localStorage.getItem('auth_token')
    const storedUser = localStorage.getItem('auth_user')

    if (storedToken && storedUser) {
      setToken(storedToken)
      setUser(JSON.parse(storedUser))
      setAuthToken(storedToken)
    }
    setLoading(false)
  }, [])

  const handleAuthSuccess = (data) => {
    setUser(data.user)
    setToken(data.access_token)
    setAuthToken(data.access_token)
    localStorage.setItem('auth_token', data.access_token)
    localStorage.setItem('auth_user', JSON.stringify(data.user))
  }

  const login = async (email, password) => {
    const data = await api.login({ email, password })
    handleAuthSuccess(data)
  }

  const register = async ({ name, email, password, usn }) => {
    const data = await api.register({ name, email, password, usn })
    handleAuthSuccess(data)
  }

  const logout = () => {
    setUser(null)
    setToken(null)
    setAuthToken(null)
    localStorage.removeItem('auth_token')
    localStorage.removeItem('auth_user')
  }

  const value = {
    user,
    token,
    loading,
    login,
    register,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}


