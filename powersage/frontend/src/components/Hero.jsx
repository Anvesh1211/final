import { ArrowRight, Zap, Clock, Leaf, TrendingUp } from 'lucide-react'
import { motion } from 'framer-motion'

export default function Hero() {
  const stats = [
    { icon: Clock, value: '<60s', label: 'Instant Results' },
    { icon: Zap, value: '±15%', label: 'Accuracy' },
    { icon: TrendingUp, value: '25yr', label: 'ROI Analysis' },
    { icon: Leaf, value: 'CO₂', label: 'Impact Report' },
  ]

  return (
    <section className="relative pt-32 pb-20 px-4 overflow-hidden">
      {/* Animated background orbs */}
      <div className="absolute top-40 left-10 w-72 h-72 bg-primary-500/30 rounded-full blur-[100px] animate-pulse-slow" />
      <div className="absolute bottom-20 right-10 w-96 h-96 bg-emerald-500/20 rounded-full blur-[120px] animate-pulse-slow animation-delay-300" />
      
      <div className="max-w-7xl mx-auto">
        <div className="text-center max-w-4xl mx-auto">
          {/* Badge */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
            className="inline-flex items-center space-x-2 bg-primary-500/10 border border-primary-500/20 rounded-full px-4 py-2 mb-8"
          >
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-primary-500"></span>
            </span>
            <span className="text-primary-400 text-sm font-medium">AI-Powered Solar Estimation</span>
          </motion.div>

          {/* Headline */}
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="text-5xl md:text-7xl font-display font-bold leading-tight mb-6"
          >
            <span className="text-white">Go Solar in</span>
            <br />
            <span className="text-gradient">60 Seconds</span>
          </motion.h1>

          {/* Subheadline */}
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="text-xl md:text-2xl text-dark-300 mb-10 max-w-2xl mx-auto leading-relaxed"
          >
            Upload your electricity bill and get instant{' '}
            <span className="text-white font-medium">solar capacity estimates</span>,{' '}
            <span className="text-white font-medium">cost savings</span>, and{' '}
            <span className="text-white font-medium">environmental impact</span> reports.
          </motion.p>

          {/* CTA Buttons */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-16"
          >
            <a
              href="#estimate"
              className="btn-primary text-lg px-8 py-4 group"
            >
              Get Free Estimate
              <ArrowRight className="ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </a>
            <a
              href="#how-it-works"
              className="btn-secondary text-lg px-8 py-4"
            >
              See How It Works
            </a>
          </motion.div>

          {/* Stats */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
            className="grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-8"
          >
            {stats.map((stat, index) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.3, delay: 0.5 + index * 0.1 }}
                className="card p-6 group hover:border-primary-500/30 transition-all duration-300"
              >
                <div className="flex flex-col items-center">
                  <div className="p-3 rounded-xl bg-primary-500/10 text-primary-400 mb-3 group-hover:bg-primary-500/20 transition-colors">
                    <stat.icon className="w-6 h-6" />
                  </div>
                  <div className="text-2xl md:text-3xl font-bold text-white mb-1">{stat.value}</div>
                  <div className="text-sm text-dark-400">{stat.label}</div>
                </div>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </div>

      {/* Scroll indicator */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.5, delay: 1 }}
        className="absolute bottom-8 left-1/2 -translate-x-1/2"
      >
        <div className="flex flex-col items-center text-dark-400">
          <span className="text-sm mb-2">Scroll to start</span>
          <div className="w-6 h-10 border-2 border-dark-600 rounded-full p-1">
            <div className="w-1.5 h-1.5 bg-primary-500 rounded-full animate-bounce mx-auto" />
          </div>
        </div>
      </motion.div>
    </section>
  )
}

