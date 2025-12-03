import { useState, useEffect } from 'react'
import { Sun, Menu, X, LogOut } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Navbar({ onLoginClick }) {
  const [isScrolled, setIsScrolled] = useState(false)
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)
  const { user, logout } = useAuth()

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20)
    }
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        isScrolled
          ? 'bg-dark-950/80 backdrop-blur-xl border-b border-dark-800/50'
          : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 md:h-20">
          {/* Logo */}
          <a href="/" className="flex items-center space-x-3 group">
            <div className="relative">
              <div className="absolute inset-0 bg-primary-500/20 rounded-xl blur-lg group-hover:bg-primary-500/30 transition-all duration-300" />
              <div className="relative bg-gradient-to-br from-primary-500 to-emerald-500 p-2.5 rounded-xl">
                <Sun className="w-6 h-6 text-white" />
              </div>
            </div>
            <span className="text-2xl font-display font-bold">
              <span className="text-primary-400">Im</span>
              <span className="text-white">Ready</span>
            </span>
          </a>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-1">
            <NavLink href="#estimate">Get Started</NavLink>
            <NavLink href="#features">Features</NavLink>
            <NavLink href="#how-it-works">How It Works</NavLink>
          </div>

          {/* CTA Button */}
          <div className="hidden md:flex items-center space-x-3">
            {user ? (
              <>
                <div className="text-sm text-dark-300 text-right">
                  <p className="text-white font-semibold">{user.name}</p>
                  {user.usn && <p className="text-xs text-dark-400">USN: {user.usn}</p>}
                </div>
                <button
                  onClick={logout}
                  className="inline-flex items-center space-x-2 rounded-lg bg-dark-800 px-4 py-2 text-sm text-white hover:bg-dark-700 transition"
                >
                  <LogOut className="w-4 h-4" />
                  <span>Sign out</span>
                </button>
              </>
            ) : (
              <button
                onClick={onLoginClick}
                className="btn-primary text-sm"
              >
                Login / Sign up
              </button>
            )}
          </div>

          {/* Mobile Menu Button */}
          <button
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            className="md:hidden p-2 rounded-lg text-dark-300 hover:text-white hover:bg-dark-800 transition-colors"
          >
            {isMobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
          </button>
        </div>

        {/* Mobile Menu */}
        {isMobileMenuOpen && (
          <div className="md:hidden py-4 border-t border-dark-800 animate-in">
            <div className="flex flex-col space-y-2">
              <MobileNavLink href="#estimate" onClick={() => setIsMobileMenuOpen(false)}>
                Get Started
              </MobileNavLink>
              <MobileNavLink href="#features" onClick={() => setIsMobileMenuOpen(false)}>
                Features
              </MobileNavLink>
              <MobileNavLink href="#how-it-works" onClick={() => setIsMobileMenuOpen(false)}>
                How It Works
              </MobileNavLink>
              {user ? (
                <button
                  onClick={() => {
                    logout()
                    setIsMobileMenuOpen(false)
                  }}
                  className="btn-primary w-full text-center mt-4 flex items-center justify-center space-x-2"
                >
                  <LogOut className="w-4 h-4" />
                  <span>Sign out</span>
                </button>
              ) : (
                <button
                  onClick={() => {
                    setIsMobileMenuOpen(false)
                    onLoginClick?.()
                  }}
                  className="btn-primary w-full text-center mt-4"
                >
                  Login / Sign up
                </button>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  )
}

function NavLink({ href, children }) {
  return (
    <a
      href={href}
      className="px-4 py-2 rounded-lg text-dark-300 hover:text-white hover:bg-dark-800/50 transition-all duration-300 font-medium"
    >
      {children}
    </a>
  )
}

function MobileNavLink({ href, onClick, children }) {
  return (
    <a
      href={href}
      onClick={onClick}
      className="px-4 py-3 rounded-lg text-dark-300 hover:text-white hover:bg-dark-800 transition-all duration-300 font-medium"
    >
      {children}
    </a>
  )
}

