import { 
  Upload, Brain, Zap, FileText, 
  Shield, Clock, BarChart3, Globe 
} from 'lucide-react'
import { motion } from 'framer-motion'

const features = [
  {
    icon: Upload,
    title: 'Easy Bill Upload',
    description: 'Simply upload your electricity bill in PDF, JPG, or PNG format. Our OCR technology extracts all the data automatically.'
  },
  {
    icon: Brain,
    title: 'AI-Powered Analysis',
    description: 'Advanced machine learning models analyze your consumption patterns to recommend the optimal solar system size.'
  },
  {
    icon: Zap,
    title: 'Instant Results',
    description: 'Get comprehensive solar estimates in under 60 seconds. No waiting, no site visits required for initial assessment.'
  },
  {
    icon: BarChart3,
    title: 'Financial Modeling',
    description: 'Detailed ROI analysis, payback period, NPV, and IRR calculations to make informed investment decisions.'
  },
  {
    icon: Globe,
    title: 'Environmental Impact',
    description: 'See your CO₂ reduction potential and equivalent environmental benefits like trees planted.'
  },
  {
    icon: FileText,
    title: 'Professional Reports',
    description: 'Generate beautiful, shareable PDF reports with all calculations, assumptions, and recommendations.'
  },
  {
    icon: Shield,
    title: 'Data Security',
    description: 'Your electricity bills and data are processed securely and never shared with third parties.'
  },
  {
    icon: Clock,
    title: '25-Year Projections',
    description: 'Long-term financial projections accounting for degradation, tariff escalation, and system performance.'
  }
]

export default function Features() {
  return (
    <section id="features" className="py-24 px-4">
      <div className="max-w-7xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <span className="inline-block px-4 py-1.5 rounded-full bg-primary-500/10 border border-primary-500/20 text-primary-400 text-sm font-medium mb-4">
            Features
          </span>
          <h2 className="text-3xl md:text-5xl font-display font-bold text-white mb-4">
            Everything you need for
            <br />
            <span className="text-gradient">solar decision-making</span>
          </h2>
          <p className="text-dark-400 text-lg max-w-2xl mx-auto">
            From bill analysis to financial modeling, ImReady provides comprehensive tools 
            to evaluate your solar investment potential.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, index) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.1 }}
              className="card-hover p-6 group"
            >
              <div className="p-3 rounded-xl bg-primary-500/10 text-primary-400 w-fit mb-4 group-hover:bg-primary-500/20 transition-colors">
                <feature.icon className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
              <p className="text-dark-400 text-sm leading-relaxed">{feature.description}</p>
            </motion.div>
          ))}
        </div>

        {/* How It Works Section */}
        <div id="how-it-works" className="mt-32">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <span className="inline-block px-4 py-1.5 rounded-full bg-primary-500/10 border border-primary-500/20 text-primary-400 text-sm font-medium mb-4">
              How It Works
            </span>
            <h2 className="text-3xl md:text-5xl font-display font-bold text-white mb-4">
              Three simple steps to
              <br />
              <span className="text-gradient">solar clarity</span>
            </h2>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {[
              {
                step: '01',
                title: 'Upload Bill',
                description: 'Upload your electricity bill or enter consumption data manually. Our system accepts PDF, JPG, and PNG files.'
              },
              {
                step: '02',
                title: 'AI Analysis',
                description: 'Our AI extracts data, analyzes patterns, and calculates optimal solar system specifications for your needs.'
              },
              {
                step: '03',
                title: 'Get Report',
                description: 'Download a comprehensive PDF report with sizing, financials, and environmental impact in seconds.'
              }
            ].map((item, index) => (
              <motion.div
                key={item.step}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: index * 0.2 }}
                className="relative"
              >
                {/* Connector line */}
                {index < 2 && (
                  <div className="hidden md:block absolute top-16 left-[60%] w-[80%] h-0.5 bg-gradient-to-r from-primary-500/50 to-transparent" />
                )}
                
                <div className="card p-8 text-center relative z-10">
                  <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500 to-emerald-500 flex items-center justify-center mx-auto mb-6 shadow-lg shadow-primary-500/25">
                    <span className="text-2xl font-bold text-white">{item.step}</span>
                  </div>
                  <h3 className="text-xl font-semibold text-white mb-3">{item.title}</h3>
                  <p className="text-dark-400">{item.description}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

        {/* CTA Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="mt-32 text-center"
        >
          <div className="card p-12 relative overflow-hidden">
            {/* Background gradient */}
            <div className="absolute inset-0 bg-gradient-to-r from-primary-500/10 via-transparent to-emerald-500/10" />
            
            <div className="relative z-10">
              <h2 className="text-3xl md:text-4xl font-display font-bold text-white mb-4">
                Ready to go solar?
              </h2>
              <p className="text-dark-400 text-lg mb-8 max-w-xl mx-auto">
                Join thousands of businesses making informed solar decisions with ImReady's 
                AI-powered estimation tool.
              </p>
              <a href="#estimate" className="btn-primary text-lg px-10 py-4">
                Get Your Free Estimate
              </a>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  )
}

