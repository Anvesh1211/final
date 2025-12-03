import { useState, useEffect } from 'react'
import { Calculator, Loader2, AlertCircle, Info } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'

const INDIAN_STATES = [
  'Andhra Pradesh', 'Delhi', 'Gujarat', 'Haryana', 'Karnataka',
  'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Punjab', 'Rajasthan',
  'Tamil Nadu', 'Telangana', 'Uttar Pradesh', 'West Bengal'
]

const CONSUMER_TYPES = [
  { value: 'residential', label: 'Residential' },
  { value: 'commercial', label: 'Commercial' },
  { value: 'industrial', label: 'Industrial' }
]

export default function ManualInput({ onComplete, isLoading, setIsLoading }) {
  const [formData, setFormData] = useState({
    monthlyKwh: '',
    annualKwh: '',
    tariffRate: '8',
    state: 'Maharashtra',
    consumerType: 'commercial',
    contractDemand: '',
    roofArea: '',
    customerName: '',
    customerEmail: ''
  })
  const [error, setError] = useState(null)
  const [inputMode, setInputMode] = useState('monthly') // 'monthly' or 'annual'
  const { user } = useAuth()

  useEffect(() => {
    if (user) {
      setFormData((prev) => ({
        ...prev,
        customerName: prev.customerName || user.name || '',
        customerEmail: prev.customerEmail || user.email || '',
      }))
    }
  }, [user])

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({ ...prev, [name]: value }))
    setError(null)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)

    // Validation
    const consumption = inputMode === 'monthly' 
      ? parseFloat(formData.monthlyKwh)
      : parseFloat(formData.annualKwh)

    if (!consumption || consumption <= 0) {
      setError('Please enter valid consumption data')
      return
    }

    if (!formData.tariffRate || parseFloat(formData.tariffRate) <= 0) {
      setError('Please enter a valid tariff rate')
      return
    }

    setIsLoading(true)

    try {
      const annualKwh = inputMode === 'monthly' 
        ? consumption * 12 
        : consumption

      const result = await api.quickEstimate({
        annualKwh,
        tariffRate: parseFloat(formData.tariffRate),
        state: formData.state,
        consumerType: formData.consumerType
      })

      // Generate report
      const reportResult = await api.generateReport({
        estimation_result: result,
        input_data: {
          annual_consumption_kwh: annualKwh,
          tariff_rate: parseFloat(formData.tariffRate),
          state: formData.state,
          consumer_type: formData.consumerType,
          solar_offset_percentage: 0.8
        },
        customer_name: formData.customerName,
        customer_email: formData.customerEmail || user?.email,
        include_assumptions: true,
        include_disclaimers: true
      })

      onComplete(result, reportResult)

    } catch (err) {
      console.error('Estimation error:', err)
      setError(err.message || 'Failed to generate estimate. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card p-8"
      >
        <div className="flex items-center justify-center mb-6">
          <div className="p-3 rounded-xl bg-primary-500/20 text-primary-400">
            <Calculator className="w-8 h-8" />
          </div>
        </div>
        
        <h2 className="text-2xl font-display font-bold text-white mb-2 text-center">
          Manual Entry
        </h2>
        <p className="text-dark-400 text-center mb-8">
          Enter your consumption details for instant solar recommendations
        </p>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Consumption Input Mode Toggle */}
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-2">
              Consumption Data
            </label>
            <div className="flex bg-dark-800/50 p-1 rounded-xl mb-4">
              <button
                type="button"
                onClick={() => setInputMode('monthly')}
                className={`flex-1 py-2 px-4 rounded-lg text-sm font-medium transition-all ${
                  inputMode === 'monthly'
                    ? 'bg-primary-500 text-white'
                    : 'text-dark-400 hover:text-white'
                }`}
              >
                Monthly
              </button>
              <button
                type="button"
                onClick={() => setInputMode('annual')}
                className={`flex-1 py-2 px-4 rounded-lg text-sm font-medium transition-all ${
                  inputMode === 'annual'
                    ? 'bg-primary-500 text-white'
                    : 'text-dark-400 hover:text-white'
                }`}
              >
                Annual
              </button>
            </div>

            {inputMode === 'monthly' ? (
              <div className="relative">
                <input
                  type="number"
                  name="monthlyKwh"
                  value={formData.monthlyKwh}
                  onChange={handleChange}
                  placeholder="Enter monthly consumption"
                  className="input-field pr-16"
                  min="0"
                  step="1"
                />
                <span className="absolute right-4 top-1/2 -translate-y-1/2 text-dark-400 text-sm">
                  kWh/month
                </span>
              </div>
            ) : (
              <div className="relative">
                <input
                  type="number"
                  name="annualKwh"
                  value={formData.annualKwh}
                  onChange={handleChange}
                  placeholder="Enter annual consumption"
                  className="input-field pr-16"
                  min="0"
                  step="1"
                />
                <span className="absolute right-4 top-1/2 -translate-y-1/2 text-dark-400 text-sm">
                  kWh/year
                </span>
              </div>
            )}
          </div>

          {/* Tariff Rate */}
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-2">
              Electricity Tariff Rate
            </label>
            <div className="relative">
              <span className="absolute left-4 top-1/2 -translate-y-1/2 text-dark-400">₹</span>
              <input
                type="number"
                name="tariffRate"
                value={formData.tariffRate}
                onChange={handleChange}
                placeholder="8.0"
                className="input-field pl-8 pr-16"
                min="0"
                step="0.1"
              />
              <span className="absolute right-4 top-1/2 -translate-y-1/2 text-dark-400 text-sm">
                per kWh
              </span>
            </div>
          </div>

          {/* Location and Consumer Type Row */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-dark-300 mb-2">
                State
              </label>
              <select
                name="state"
                value={formData.state}
                onChange={handleChange}
                className="input-field"
              >
                {INDIAN_STATES.map(state => (
                  <option key={state} value={state}>{state}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-dark-300 mb-2">
                Consumer Type
              </label>
              <select
                name="consumerType"
                value={formData.consumerType}
                onChange={handleChange}
                className="input-field"
              >
                {CONSUMER_TYPES.map(type => (
                  <option key={type.value} value={type.value}>{type.label}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Optional Fields */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-dark-300 mb-2">
                Contract Demand (Optional)
              </label>
              <div className="relative">
                <input
                  type="number"
                  name="contractDemand"
                  value={formData.contractDemand}
                  onChange={handleChange}
                  placeholder="e.g., 100"
                  className="input-field pr-12"
                  min="0"
                />
                <span className="absolute right-4 top-1/2 -translate-y-1/2 text-dark-400 text-sm">
                  kVA
                </span>
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-dark-300 mb-2">
                Roof Area (Optional)
              </label>
              <div className="relative">
                <input
                  type="number"
                  name="roofArea"
                  value={formData.roofArea}
                  onChange={handleChange}
                  placeholder="e.g., 500"
                  className="input-field pr-12"
                  min="0"
                />
                <span className="absolute right-4 top-1/2 -translate-y-1/2 text-dark-400 text-sm">
                  sq.m
                </span>
              </div>
            </div>
          </div>

          {/* Customer Name */}
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-2">
              Customer/Project Name (Optional)
            </label>
            <input
              type="text"
              name="customerName"
              value={formData.customerName}
              onChange={handleChange}
              placeholder="Enter name for the report"
              className="input-field"
              disabled={!!user?.name}
            />
            {user?.name && (
              <p className="text-xs text-dark-500 mt-1">Using your account name</p>
            )}
          </div>

          {/* Customer Email */}
          <div>
            <label className="block text-sm font-medium text-dark-300 mb-2">
              Contact Email (Optional)
            </label>
            <input
              type="email"
              name="customerEmail"
              value={formData.customerEmail}
              onChange={handleChange}
              placeholder="you@example.com"
              className="input-field"
              disabled={!!user?.email}
            />
            {user?.email ? (
              <p className="text-xs text-dark-500 mt-1">Using your account email</p>
            ) : (
              <p className="text-xs text-dark-500 mt-1">Add an email to receive the report link</p>
            )}
          </div>

          {/* Info Box */}
          <div className="flex items-start space-x-3 p-4 rounded-xl bg-dark-800/50 border border-dark-700">
            <Info className="w-5 h-5 text-primary-400 flex-shrink-0 mt-0.5" />
            <p className="text-sm text-dark-400">
              Solar yields are calculated based on your state's average solar irradiance. 
              For more accurate results, provide your electricity bill with actual consumption data.
            </p>
          </div>

          {/* Error Message */}
          <AnimatePresence>
            {error && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                className="flex items-center space-x-2 text-red-400 bg-red-500/10 border border-red-500/20 rounded-xl p-4"
              >
                <AlertCircle className="w-5 h-5 flex-shrink-0" />
                <span className="text-sm">{error}</span>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading}
            className={`w-full btn-primary py-4 text-lg ${
              isLoading ? 'opacity-50 cursor-not-allowed' : ''
            }`}
          >
            {isLoading ? (
              <span className="flex items-center justify-center">
                <Loader2 className="w-5 h-5 animate-spin mr-2" />
                Calculating...
              </span>
            ) : (
              'Generate Solar Estimate'
            )}
          </button>
        </form>
      </motion.div>
    </div>
  )
}

