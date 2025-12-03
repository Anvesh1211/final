import axios from 'axios'

const API_BASE_URL = '/api/v1'

// Create axios instance
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    Accept: 'application/json',
  },
})

export const setAuthToken = (token) => {
  if (token) {
    apiClient.defaults.headers.common.Authorization = `Bearer ${token}`
  } else {
    delete apiClient.defaults.headers.common.Authorization
  }
}

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle structured error responses
    const detail = error.response?.data?.detail
    
    let message = 'An error occurred'
    
    if (detail) {
      if (typeof detail === 'string') {
        message = detail
      } else if (typeof detail === 'object') {
        // Extract message from structured error
        message = detail.message || detail.error || JSON.stringify(detail)
        
        // Preserve the full error object for components to parse
        error.parsedDetail = detail
      }
    } else {
      message = error.message || 'An error occurred'
    }
    
    // Create error with message but preserve original error
    const enhancedError = new Error(message)
    enhancedError.originalError = error
    enhancedError.response = error.response
    
    return Promise.reject(enhancedError)
  }
)

export const api = {
  /**
   * Health check
   */
  async healthCheck() {
    const response = await apiClient.get('/health')
    return response.data
  },

  /**
   * Upload electricity bill
   * @param {File} file - The bill file to upload
   */
  async uploadBill(file) {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await apiClient.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  /**
   * Extract data from uploaded bill
   * @param {string} fileId - The file ID from upload
   */
  async extractBillData(fileId) {
    const response = await apiClient.post(`/extract/${fileId}`)
    return response.data
  },

  /**
   * Get solar estimation from uploaded bill
   * @param {string} fileId - The file ID from upload
   * @param {Object} options - Additional options
   */
  async estimateFromBill(fileId, options = {}) {
    const params = new URLSearchParams()
    if (options.solarOffset) params.append('solar_offset', options.solarOffset)
    if (options.consumerType) params.append('consumer_type', options.consumerType)
    
    const response = await apiClient.post(
      `/estimate/from-bill/${fileId}?${params.toString()}`
    )
    return response.data
  },

  /**
   * Get solar estimation from manual input
   * @param {Object} data - Manual input data
   */
  async estimateFromManual(data) {
    const response = await apiClient.post('/estimate/manual', data)
    return response.data
  },

  /**
   * Quick estimation with minimal inputs
   * @param {Object} data - Quick input data
   */
  async quickEstimate(data) {
    const formData = new FormData()
    formData.append('annual_kwh', data.annualKwh)
    formData.append('tariff_rate', data.tariffRate)
    if (data.state) formData.append('state', data.state)
    if (data.consumerType) formData.append('consumer_type', data.consumerType)
    
    const response = await apiClient.post('/estimate/quick', formData)
    return response.data
  },

  /**
   * Generate PDF report
   * @param {Object} data - Report request data
   */
  async generateReport(data) {
    const response = await apiClient.post('/report/generate', data)
    return response.data
  },

  /**
   * Complete flow - upload to report in one call
   * @param {File} file - The bill file (optional)
   * @param {Object} options - Additional options
   */
  async completeFlow(file, options = {}) {
    const formData = new FormData()
    
    if (file) {
      formData.append('file', file)
    }
    
    if (options.annualKwh) formData.append('annual_kwh', options.annualKwh)
    if (options.monthlyKwh) formData.append('monthly_kwh', options.monthlyKwh)
    formData.append('tariff_rate', options.tariffRate || 8.0)
    if (options.state) formData.append('state', options.state)
    if (options.city) formData.append('city', options.city)
    formData.append('consumer_type', options.consumerType || 'commercial')
    if (options.customerName) formData.append('customer_name', options.customerName)
    if (options.customerEmail) formData.append('customer_email', options.customerEmail)
    formData.append('generate_pdf', options.generatePdf !== false)
    
    const response = await apiClient.post('/complete-flow', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  /**
   * Get list of supported utilities
   */
  async getUtilities() {
    const response = await apiClient.get('/utilities')
    return response.data
  },

  /**
   * Get list of supported cities
   */
  async getCities() {
    const response = await apiClient.get('/cities')
    return response.data
  },

  /**
   * Get solar yields by state/region
   */
  async getSolarYields() {
    const response = await apiClient.get('/solar-yields')
    return response.data
  },

  /**
   * Download report PDF
   * @param {string} filename - The report filename
   */
  getReportDownloadUrl(filename) {
    return `${API_BASE_URL}/report/download/${filename}`
  },

  /**
   * User registration
   */
  async register(data) {
    const response = await apiClient.post('/auth/register', data)
    return response.data
  },

  /**
   * User login
   */
  async login(data) {
    const response = await apiClient.post('/auth/login', data)
    return response.data
  },

  /**
   * Get current user profile
   */
  async getProfile() {
    const response = await apiClient.get('/auth/me')
    return response.data
  }
}

export default api

