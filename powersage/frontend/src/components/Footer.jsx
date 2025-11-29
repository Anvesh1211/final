import { Sun, Mail, Phone, MapPin, Github, Twitter, Linkedin } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="bg-dark-950 border-t border-dark-800 pt-16 pb-8">
      <div className="max-w-7xl mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-12 mb-12">
          {/* Brand */}
          <div className="md:col-span-2">
            <a href="/" className="flex items-center space-x-3 mb-4">
              <div className="bg-gradient-to-br from-primary-500 to-emerald-500 p-2 rounded-xl">
                <Sun className="w-6 h-6 text-white" />
              </div>
              <span className="text-2xl font-display font-bold">
                <span className="text-primary-400">Im</span>
                <span className="text-white">Ready</span>
              </span>
            </a>
            <p className="text-dark-400 max-w-sm mb-6">
              Instant solar estimation tool powered by AI. Upload your electricity bill 
              and get comprehensive solar recommendations in seconds.
            </p>
            <div className="flex space-x-4">
              <SocialLink href="#" icon={Twitter} />
              <SocialLink href="#" icon={Linkedin} />
              <SocialLink href="#" icon={Github} />
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="text-white font-semibold mb-4">Quick Links</h4>
            <ul className="space-y-3">
              <FooterLink href="#estimate">Get Started</FooterLink>
              <FooterLink href="#features">Features</FooterLink>
              <FooterLink href="#how-it-works">How It Works</FooterLink>
              <FooterLink href="/docs">API Documentation</FooterLink>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="text-white font-semibold mb-4">Contact</h4>
            <ul className="space-y-3">
              <li className="flex items-center text-dark-400 hover:text-white transition-colors">
                <Mail className="w-4 h-4 mr-2" />
                <a href="mailto:contact@imready.solar">contact@imready.solar</a>
              </li>
              <li className="flex items-center text-dark-400 hover:text-white transition-colors">
                <Phone className="w-4 h-4 mr-2" />
                <a href="tel:+919876543210">+91 98765 43210</a>
              </li>
              <li className="flex items-start text-dark-400">
                <MapPin className="w-4 h-4 mr-2 mt-1" />
                <span>Pune, Maharashtra, India</span>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="pt-8 border-t border-dark-800">
          <div className="flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
            <p className="text-dark-500 text-sm">
              © {new Date().getFullYear()} ImReady Solar Solutions. All rights reserved.
            </p>
            <div className="flex space-x-6 text-sm">
              <a href="#" className="text-dark-500 hover:text-white transition-colors">
                Privacy Policy
              </a>
              <a href="#" className="text-dark-500 hover:text-white transition-colors">
                Terms of Service
              </a>
              <a href="#" className="text-dark-500 hover:text-white transition-colors">
                Cookie Policy
              </a>
            </div>
          </div>
        </div>
      </div>
    </footer>
  )
}

function FooterLink({ href, children }) {
  return (
    <li>
      <a 
        href={href} 
        className="text-dark-400 hover:text-white transition-colors"
      >
        {children}
      </a>
    </li>
  )
}

function SocialLink({ href, icon: Icon }) {
  return (
    <a
      href={href}
      className="p-2 rounded-lg bg-dark-800 text-dark-400 hover:text-white hover:bg-dark-700 transition-colors"
    >
      <Icon className="w-5 h-5" />
    </a>
  )
}

