import { useState } from 'react'
import { 
  Sun, Zap, PiggyBank, Leaf, Download, Share2, 
  ArrowLeft, TrendingUp, Calendar, Battery, 
  Gauge, IndianRupee, TreePine, Factory
} from 'lucide-react'
import { motion } from 'framer-motion'
import { 
  AreaChart, Area, BarChart, Bar, XAxis, YAxis, 
  CartesianGrid, Tooltip, ResponsiveContainer 
} from 'recharts'

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

export default function Results({ result, report, onReset }) {
  const [activeTab, setActiveTab] = useState('overview')

  // Format numbers
  const formatNumber = (num, decimals = 0) => {
    if (num >= 100000) return (num / 100000).toFixed(1) + ' L'
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K'
    return num.toFixed(decimals)
  }

  const formatCurrency = (num) => {
    if (num >= 10000000) return '₹' + (num / 10000000).toFixed(2) + ' Cr'
    if (num >= 100000) return '₹' + (num / 100000).toFixed(2) + ' L'
    if (num >= 1000) return '₹' + (num / 1000).toFixed(1) + 'K'
    return '₹' + num.toFixed(0)
  }

  // Prepare chart data
  const monthlyData = result.monthly_generation_kwh?.map((value, index) => ({
    month: MONTHS[index],
    generation: Math.round(value),
  })) || []

  // Key metrics cards data
  const keyMetrics = [
    {
      icon: Sun,
      label: 'Solar Capacity',
      value: result.recommended_capacity_kwp?.toFixed(1),
      unit: 'kWp',
      color: 'from-amber-500 to-orange-500',
      bgColor: 'bg-amber-500/10',
      borderColor: 'border-amber-500/20'
    },
    {
      icon: Zap,
      label: 'Annual Generation',
      value: formatNumber(result.annual_generation_kwh),
      unit: 'kWh',
      color: 'from-blue-500 to-cyan-500',
      bgColor: 'bg-blue-500/10',
      borderColor: 'border-blue-500/20'
    },
    {
      icon: PiggyBank,
      label: 'Annual Savings',
      value: formatCurrency(result.annual_savings_inr),
      unit: '/year',
      color: 'from-emerald-500 to-green-500',
      bgColor: 'bg-emerald-500/10',
      borderColor: 'border-emerald-500/20'
    },
    {
      icon: Leaf,
      label: 'CO₂ Reduction',
      value: result.co2_reduction_tons_year?.toFixed(1),
      unit: 'tons/yr',
      color: 'from-teal-500 to-emerald-500',
      bgColor: 'bg-teal-500/10',
      borderColor: 'border-teal-500/20'
    }
  ]

  const handleDownload = () => {
    if (report?.pdf_url) {
      window.open(report.pdf_url, '_blank')
    }
  }

  const handleShare = async () => {
    if (report?.share_url) {
      try {
        await navigator.clipboard.writeText(window.location.origin + report.share_url)
        alert('Share link copied to clipboard!')
      } catch (err) {
        console.error('Failed to copy:', err)
      }
    }
  }

  return (
    <div className="min-h-screen py-24 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-col md:flex-row md:items-center justify-between mb-8"
        >
          <div>
            <button
              onClick={onReset}
              className="flex items-center text-dark-400 hover:text-white mb-4 transition-colors"
            >
              <ArrowLeft className="w-4 h-4 mr-2" />
              New Estimation
            </button>
            <h1 className="text-3xl md:text-4xl font-display font-bold text-white">
              Your Solar Analysis
            </h1>
            <p className="text-dark-400 mt-2">
              Personalized recommendations based on your consumption data
            </p>
          </div>

          <div className="flex items-center space-x-3 mt-4 md:mt-0">
            <button
              onClick={handleShare}
              className="btn-secondary"
            >
              <Share2 className="w-4 h-4 mr-2" />
              Share
            </button>
            <button
              onClick={handleDownload}
              className="btn-primary"
            >
              <Download className="w-4 h-4 mr-2" />
              Download PDF
            </button>
          </div>
        </motion.div>

        {/* Key Metrics Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8"
        >
          {keyMetrics.map((metric, index) => (
            <motion.div
              key={metric.label}
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.2 + index * 0.1 }}
              className={`card p-6 ${metric.borderColor} border-2`}
            >
              <div className={`inline-flex p-3 rounded-xl ${metric.bgColor} mb-4`}>
                <metric.icon className={`w-6 h-6 bg-gradient-to-r ${metric.color} bg-clip-text text-transparent`} 
                  style={{ color: metric.color.includes('amber') ? '#f59e0b' : 
                           metric.color.includes('blue') ? '#3b82f6' :
                           metric.color.includes('emerald') ? '#10b981' : '#14b8a6' }} />
              </div>
              <p className="text-dark-400 text-sm mb-1">{metric.label}</p>
              <div className="flex items-baseline">
                <span className="text-2xl md:text-3xl font-bold text-white">{metric.value}</span>
                <span className="text-dark-400 text-sm ml-1">{metric.unit}</span>
              </div>
            </motion.div>
          ))}
        </motion.div>

        {/* Tab Navigation */}
        <div className="flex space-x-2 mb-6 overflow-x-auto pb-2">
          {[
            { id: 'overview', label: 'Overview' },
            { id: 'financial', label: 'Financial' },
            { id: 'environmental', label: 'Environmental' },
            { id: 'system', label: 'System Details' }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-6 py-2.5 rounded-xl font-medium whitespace-nowrap transition-all ${
                activeTab === tab.id
                  ? 'bg-primary-500 text-white'
                  : 'bg-dark-800 text-dark-400 hover:text-white'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        <motion.div
          key={activeTab}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          {activeTab === 'overview' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Monthly Generation Chart */}
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Monthly Generation Forecast</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={monthlyData}>
                      <defs>
                        <linearGradient id="colorGeneration" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3}/>
                          <stop offset="95%" stopColor="#22c55e" stopOpacity={0}/>
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                      <XAxis dataKey="month" stroke="#64748b" fontSize={12} />
                      <YAxis stroke="#64748b" fontSize={12} />
                      <Tooltip 
                        contentStyle={{ 
                          backgroundColor: '#1e293b', 
                          border: '1px solid #334155',
                          borderRadius: '8px'
                        }}
                        labelStyle={{ color: '#fff' }}
                      />
                      <Area 
                        type="monotone" 
                        dataKey="generation" 
                        stroke="#22c55e" 
                        strokeWidth={2}
                        fillOpacity={1} 
                        fill="url(#colorGeneration)" 
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Quick Stats */}
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Quick Insights</h3>
                <div className="space-y-4">
                  <InsightRow 
                    icon={Calendar} 
                    label="Payback Period" 
                    value={`${result.payback_years?.toFixed(1)} years`}
                    subtext="Time to recover investment"
                  />
                  <InsightRow 
                    icon={TrendingUp} 
                    label="ROI" 
                    value={`${result.roi_percentage?.toFixed(0)}%`}
                    subtext="Return on investment"
                  />
                  <InsightRow 
                    icon={Gauge} 
                    label="CUF" 
                    value={`${result.capacity_utilization_factor?.toFixed(1)}%`}
                    subtext="Capacity utilization factor"
                  />
                  <InsightRow 
                    icon={Battery} 
                    label="Specific Yield" 
                    value={`${result.specific_yield?.toFixed(0)} kWh/kWp`}
                    subtext="Annual energy per kWp"
                  />
                </div>
                
                {/* ML Model Insights */}
                {result.ml_insights && result.ml_insights.predicted_monthly_bill && (
                  <div className="mt-6 pt-6 border-t border-dark-800">
                    <div className="flex items-center space-x-2 mb-3">
                      <div className="p-1.5 rounded-lg bg-purple-500/10">
                        <TrendingUp className="w-4 h-4 text-purple-400" />
                      </div>
                      <h4 className="text-sm font-semibold text-white">AI-Powered Insights</h4>
                    </div>
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-xs text-dark-400">Predicted Monthly Bill</span>
                        <span className="text-sm font-semibold text-purple-400">
                          ₹{result.ml_insights.predicted_monthly_bill?.toFixed(0)}
                        </span>
                      </div>
                      {result.ml_insights.prediction_confidence && (
                        <div className="flex justify-between items-center">
                          <span className="text-xs text-dark-400">Prediction Confidence</span>
                          <span className="text-xs text-dark-300">
                            {(result.ml_insights.prediction_confidence * 100).toFixed(0)}%
                          </span>
                        </div>
                      )}
                      {result.ml_insights.prediction_method && (
                        <div className="flex justify-between items-center">
                          <span className="text-xs text-dark-400">Method</span>
                          <span className="text-xs text-dark-300 capitalize">
                            {result.ml_insights.prediction_method.replace('_', ' ')}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === 'financial' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-6">Investment Analysis</h3>
                <div className="space-y-6">
                  <FinancialRow label="Total Investment" value={formatCurrency(result.total_investment_inr)} />
                  <FinancialRow label="Annual Savings (Year 1)" value={formatCurrency(result.annual_savings_inr)} highlight />
                  <FinancialRow label="Monthly Savings" value={formatCurrency(result.monthly_savings_inr)} />
                  <FinancialRow label="Simple Payback" value={`${result.payback_years?.toFixed(1)} years`} />
                  <FinancialRow label="LCOE" value={`₹${result.lcoe?.toFixed(2)}/kWh`} />
                </div>
              </div>

              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-6">Returns & Value</h3>
                <div className="space-y-6">
                  <FinancialRow label="ROI" value={`${result.roi_percentage?.toFixed(0)}%`} highlight />
                  <FinancialRow label="IRR" value={`${result.irr_percentage?.toFixed(1)}%`} />
                  <FinancialRow label="NPV (25 years)" value={formatCurrency(result.npv_25yr)} highlight />
                </div>

                <div className="mt-8 p-4 rounded-xl bg-primary-500/10 border border-primary-500/20">
                  <p className="text-sm text-primary-400">
                    💡 Your solar investment will generate significant returns over its 25-year lifetime, 
                    far exceeding traditional investment options.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'environmental' && (
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="card p-8 text-center"
              >
                <div className="inline-flex p-4 rounded-2xl bg-emerald-500/20 mb-4">
                  <Leaf className="w-10 h-10 text-emerald-400" />
                </div>
                <div className="text-4xl font-bold text-white mb-2">
                  {result.co2_reduction_tons_year?.toFixed(1)}
                </div>
                <p className="text-dark-400">Tons CO₂ reduced per year</p>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.1 }}
                className="card p-8 text-center"
              >
                <div className="inline-flex p-4 rounded-2xl bg-green-500/20 mb-4">
                  <TreePine className="w-10 h-10 text-green-400" />
                </div>
                <div className="text-4xl font-bold text-white mb-2">
                  {result.trees_equivalent?.toLocaleString()}
                </div>
                <p className="text-dark-400">Equivalent trees planted</p>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2 }}
                className="card p-8 text-center"
              >
                <div className="inline-flex p-4 rounded-2xl bg-teal-500/20 mb-4">
                  <Factory className="w-10 h-10 text-teal-400" />
                </div>
                <div className="text-4xl font-bold text-white mb-2">
                  {result.co2_reduction_lifetime?.toFixed(0)}
                </div>
                <p className="text-dark-400">Lifetime CO₂ reduction (tons)</p>
              </motion.div>

              <div className="lg:col-span-3 card p-6">
                <h3 className="text-lg font-semibold text-white mb-4">Your Environmental Impact Story</h3>
                <div className="prose prose-invert max-w-none">
                  <p className="text-dark-300">
                    By installing a <span className="text-primary-400 font-semibold">{result.recommended_capacity_kwp?.toFixed(1)} kWp</span> solar 
                    system, you'll prevent <span className="text-primary-400 font-semibold">{result.co2_reduction_tons_year?.toFixed(1)} tons</span> of 
                    CO₂ emissions annually. Over 25 years, that's equivalent to planting{' '}
                    <span className="text-primary-400 font-semibold">{result.trees_equivalent?.toLocaleString()} trees</span> or 
                    taking multiple cars off the road permanently.
                  </p>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'system' && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-6">System Specifications</h3>
                <div className="space-y-4">
                  <SystemRow label="Recommended Capacity" value={`${result.recommended_capacity_kwp?.toFixed(1)} kWp`} />
                  <SystemRow label="Minimum Capacity" value={`${result.minimum_capacity_kwp?.toFixed(1)} kWp`} />
                  <SystemRow label="Maximum Capacity" value={`${result.maximum_capacity_kwp?.toFixed(1)} kWp`} />
                  <SystemRow label="Estimated Panels" value={`${result.estimated_panels} panels`} />
                  <SystemRow label="Required Roof Area" value={`${result.required_area_sqm?.toFixed(0)} sq.m`} />
                </div>
              </div>

              <div className="card p-6">
                <h3 className="text-lg font-semibold text-white mb-6">Performance Metrics</h3>
                <div className="space-y-4">
                  <SystemRow label="Annual Generation" value={`${formatNumber(result.annual_generation_kwh)} kWh`} />
                  <SystemRow label="Specific Yield" value={`${result.specific_yield?.toFixed(0)} kWh/kWp/year`} />
                  <SystemRow label="Capacity Utilization Factor" value={`${result.capacity_utilization_factor?.toFixed(1)}%`} />
                </div>

                <div className="mt-6 p-4 rounded-xl bg-dark-800/50 border border-dark-700">
                  <p className="text-xs text-dark-400">
                    * System specifications are indicative. Final design may vary based on site survey, 
                    shading analysis, and equipment selection.
                  </p>
                </div>
              </div>
            </div>
          )}
        </motion.div>

        {/* Report Info */}
        {report && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="mt-8 p-6 card border-primary-500/20"
          >
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div>
                <p className="text-white font-medium">Report #{report.report_id}</p>
                <p className="text-dark-400 text-sm">Generated on {new Date(report.created_at).toLocaleString()}</p>
              </div>
              <button onClick={handleDownload} className="btn-primary">
                <Download className="w-4 h-4 mr-2" />
                Download Full Report
              </button>
            </div>
          </motion.div>
        )}
      </div>
    </div>
  )
}

function InsightRow({ icon: Icon, label, value, subtext }) {
  return (
    <div className="flex items-center space-x-4 p-3 rounded-xl bg-dark-800/50 hover:bg-dark-800 transition-colors">
      <div className="p-2 rounded-lg bg-primary-500/10">
        <Icon className="w-5 h-5 text-primary-400" />
      </div>
      <div className="flex-1">
        <p className="text-sm text-dark-400">{label}</p>
        <p className="text-white font-semibold">{value}</p>
      </div>
    </div>
  )
}

function FinancialRow({ label, value, highlight = false }) {
  return (
    <div className="flex justify-between items-center py-3 border-b border-dark-800 last:border-0">
      <span className="text-dark-400">{label}</span>
      <span className={`font-semibold ${highlight ? 'text-primary-400 text-lg' : 'text-white'}`}>
        {value}
      </span>
    </div>
  )
}

function SystemRow({ label, value }) {
  return (
    <div className="flex justify-between items-center py-3 border-b border-dark-800 last:border-0">
      <span className="text-dark-400">{label}</span>
      <span className="text-white font-medium">{value}</span>
    </div>
  )
}

