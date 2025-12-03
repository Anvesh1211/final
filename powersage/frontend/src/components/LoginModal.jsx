import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { X } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const initialForm = {
  name: '',
  email: '',
  password: '',
  usn: '',
}

export default function LoginModal({ open, onClose }) {
  const { login, register } = useAuth()
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState(initialForm)
  const [error, setError] = useState(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  if (!open) return null

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  const switchMode = (nextMode) => {
    setMode(nextMode)
    setError(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    setIsSubmitting(true)
    try {
      if (mode === 'login') {
        await login(form.email, form.password)
      } else {
        await register({
          name: form.name,
          email: form.email,
          password: form.password,
          usn: form.usn || undefined,
        })
      }
      setForm(initialForm)
      onClose()
    } catch (err) {
      setError(err.message || 'Authentication failed')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 px-4">
      <AnimatePresence>
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.9 }}
          className="w-full max-w-md rounded-2xl bg-dark-900 p-6 shadow-2xl border border-dark-700 relative"
        >
          <button
            onClick={onClose}
            className="absolute top-4 right-4 text-dark-400 hover:text-white"
          >
            <X className="w-5 h-5" />
          </button>

          <div className="mb-6">
            <div className="flex space-x-4">
              <button
                className={`flex-1 py-2 rounded-lg font-medium ${
                  mode === 'login' ? 'bg-primary-500 text-white' : 'text-dark-300 bg-dark-800'
                }`}
                onClick={() => switchMode('login')}
              >
                Login
              </button>
              <button
                className={`flex-1 py-2 rounded-lg font-medium ${
                  mode === 'signup' ? 'bg-primary-500 text-white' : 'text-dark-300 bg-dark-800'
                }`}
                onClick={() => switchMode('signup')}
              >
                Sign Up
              </button>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'signup' && (
              <>
                <div>
                  <label className="text-sm text-dark-300 mb-1 block">Full Name</label>
                  <input
                    type="text"
                    name="name"
                    value={form.name}
                    onChange={handleChange}
                    required
                    className="input-field"
                    placeholder="Anvesh Chaurpagar"
                  />
                </div>
                <div>
                  <label className="text-sm text-dark-300 mb-1 block">USN (Optional)</label>
                  <input
                    type="text"
                    name="usn"
                    value={form.usn}
                    onChange={handleChange}
                    className="input-field"
                    placeholder="Student ID / Reference"
                  />
                </div>
              </>
            )}

            <div>
              <label className="text-sm text-dark-300 mb-1 block">Email</label>
              <input
                type="email"
                name="email"
                value={form.email}
                onChange={handleChange}
                required
                className="input-field"
                placeholder="you@example.com"
              />
            </div>

            <div>
              <label className="text-sm text-dark-300 mb-1 block">Password</label>
              <input
                type="password"
                name="password"
                value={form.password}
                onChange={handleChange}
                required
                className="input-field"
                placeholder="********"
                minLength={6}
              />
            </div>

            {error && (
              <div className="text-red-400 text-sm bg-red-500/10 border border-red-500/20 rounded-xl p-3">
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={isSubmitting}
              className="btn-primary w-full py-3 font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isSubmitting ? 'Please wait...' : mode === 'login' ? 'Login' : 'Create Account'}
            </button>
          </form>
        </motion.div>
      </AnimatePresence>
    </div>
  )
}


