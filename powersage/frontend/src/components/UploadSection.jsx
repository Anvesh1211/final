import { useState, useCallback, useEffect } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, Image, AlertCircle, CheckCircle, Loader2, Info } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'

export default function UploadSection({ onComplete, isLoading, setIsLoading, onSwitchToManual }) {
  const [uploadedFile, setUploadedFile] = useState(null)
  const [error, setError] = useState(null)
  const [processingStep, setProcessingStep] = useState('')
  const [customerName, setCustomerName] = useState('')
  const [customerEmail, setCustomerEmail] = useState('')
  const { user } = useAuth()

  useEffect(() => {
    if (user) {
      setCustomerName(user.name || '')
      setCustomerEmail(user.email || '')
    }
  }, [user])

  const onDrop = useCallback((acceptedFiles, rejectedFiles) => {
    setError(null)
    
    if (rejectedFiles.length > 0) {
      const rejection = rejectedFiles[0]
      if (rejection.errors[0]?.code === 'file-too-large') {
        setError('File is too large. Maximum size is 10MB.')
      } else if (rejection.errors[0]?.code === 'file-invalid-type') {
        setError('Invalid file type. Please upload PDF, JPG, or PNG.')
      } else {
        setError('Failed to upload file. Please try again.')
      }
      return
    }

    if (acceptedFiles.length > 0) {
      setUploadedFile(acceptedFiles[0])
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    multiple: false
  })

  const handleSubmit = async () => {
    if (!uploadedFile) return

    setIsLoading(true)
    setError(null)

    try {
      // Step 1: Upload file
      setProcessingStep('Uploading bill...')
      
      const result = await api.completeFlow(uploadedFile, {
        customerName: customerName || user?.name,
        customerEmail: customerEmail || user?.email,
        generatePdf: true
      })

      setProcessingStep('Complete!')
      
      // Pass results to parent
      onComplete(result.estimation, result.report)

    } catch (err) {
      console.error('Processing error:', err)
      
      // Parse error response for better user experience
      let errorMessage = 'Failed to process bill. Please try again.'
      let showManualEntry = true
      
      // Check for structured error response
      const detail = err.originalError?.parsedDetail || err.response?.data?.detail || err.parsedDetail
      
      if (detail) {
        if (typeof detail === 'object') {
          // Handle structured error response
          if (detail.ocr_error) {
            errorMessage = detail.ocr_error
          } else if (detail.message) {
            errorMessage = detail.message
            if (detail.solutions && Array.isArray(detail.solutions)) {
              errorMessage += '\n\n' + detail.solutions.join('\n')
            }
          } else if (detail.error) {
            errorMessage = detail.error
          }
        } else if (typeof detail === 'string') {
          errorMessage = detail
        }
      } else if (err.message && err.message !== '[object Object]') {
        errorMessage = err.message
      }
      
      // Clean up any "[object Object]" strings
      if (errorMessage.includes('[object Object]')) {
        errorMessage = 'Unable to extract data from the bill. Please use Manual Entry or ensure the image is clear and readable.'
      }
      
      setError(errorMessage)
    } finally {
      setIsLoading(false)
      setProcessingStep('')
    }
  }

  const getFileIcon = () => {
    if (!uploadedFile) return <Upload className="w-12 h-12" />
    if (uploadedFile.type === 'application/pdf') return <FileText className="w-12 h-12" />
    return <Image className="w-12 h-12" />
  }

  const formatFileSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B'
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
  }

  return (
    <div className="max-w-2xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="card p-8"
      >
        <h2 className="text-2xl font-display font-bold text-white mb-2 text-center">
          Upload Your Electricity Bill
        </h2>
        <p className="text-dark-400 text-center mb-4">
          We'll extract your consumption data using OCR and generate instant solar recommendations
        </p>
        <div className="flex items-center justify-center mb-8">
          <div className="inline-flex items-center space-x-2 px-4 py-2 rounded-lg bg-dark-800/50 border border-dark-700">
            <Info className="w-4 h-4 text-primary-400" />
            <span className="text-xs text-dark-400">
              If OCR is unavailable, use <span className="text-primary-400 font-medium">Manual Entry</span> tab
            </span>
          </div>
        </div>

        {/* Dropzone */}
        <div
          {...getRootProps()}
          className={`dropzone ${isDragActive ? 'active' : ''} ${uploadedFile ? 'border-primary-500/50' : ''}`}
        >
          <input {...getInputProps()} />
          
          <div className="flex flex-col items-center text-center">
            <div className={`p-4 rounded-2xl mb-4 ${
              uploadedFile 
                ? 'bg-primary-500/20 text-primary-400' 
                : 'bg-dark-700/50 text-dark-400'
            } transition-colors`}>
              {getFileIcon()}
            </div>
            
            {uploadedFile ? (
              <>
                <p className="text-white font-medium mb-1">{uploadedFile.name}</p>
                <p className="text-dark-400 text-sm">{formatFileSize(uploadedFile.size)}</p>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    setUploadedFile(null)
                  }}
                  className="mt-4 text-primary-400 hover:text-primary-300 text-sm font-medium"
                >
                  Change file
                </button>
              </>
            ) : (
              <>
                <p className="text-white font-medium mb-2">
                  {isDragActive ? 'Drop your file here' : 'Drag & drop your bill here'}
                </p>
                <p className="text-dark-400 text-sm mb-4">or click to browse</p>
                <div className="flex items-center space-x-4 text-xs text-dark-500">
                  <span>PDF</span>
                  <span>•</span>
                  <span>JPG</span>
                  <span>•</span>
                  <span>PNG</span>
                  <span>•</span>
                  <span>Max 10MB</span>
                </div>
              </>
            )}
          </div>
        </div>

        {/* Customer Name (Optional) */}
        {uploadedFile && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="mt-6"
          >
            <label className="block text-sm font-medium text-dark-300 mb-2">
              Customer Name (Optional)
            </label>
            <input
              type="text"
              value={customerName}
              onChange={(e) => setCustomerName(e.target.value)}
              placeholder="Enter name for the report"
              className="input-field"
              disabled={!!user?.name}
            />
            {user?.name && (
              <p className="text-xs text-dark-500 mt-1">Using your account name</p>
            )}
          </motion.div>
        )}

        {uploadedFile && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="mt-4"
          >
            <label className="block text-sm font-medium text-dark-300 mb-2">
              Contact Email (optional)
            </label>
            <input
              type="email"
              value={customerEmail}
              onChange={(e) => setCustomerEmail(e.target.value)}
              placeholder="you@example.com"
              className="input-field"
              disabled={!!user?.email}
            />
            {user?.email ? (
              <p className="text-xs text-dark-500 mt-1">Using your account email</p>
            ) : (
              <p className="text-xs text-dark-500 mt-1">Add an email to receive follow-ups</p>
            )}
          </motion.div>
        )}

        {/* Error Message */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="mt-6 bg-red-500/10 border border-red-500/20 rounded-xl p-4"
            >
              <div className="flex items-start space-x-3">
                <AlertCircle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
                <div className="flex-1">
                  <p className="text-sm text-red-400 font-medium mb-2">Unable to Process Bill</p>
                  <div className="text-sm text-red-300 whitespace-pre-line leading-relaxed">{error}</div>
                  
                  {/* Check if it's an OCR/Tesseract error */}
                  {error.includes('Tesseract') || error.includes('OCR') ? (
                    <div className="mt-4 pt-4 border-t border-red-500/20">
                      <p className="text-xs text-yellow-400 mb-2 font-medium">📋 To Enable Bill Upload:</p>
                      <ol className="text-xs text-red-300/80 space-y-1 ml-4 list-decimal">
                        <li>Install Tesseract OCR on your system</li>
                        <li>Restart the backend server</li>
                        <li>Try uploading again</li>
                      </ol>
                      <a 
                        href="https://github.com/UB-Mannheim/tesseract/wiki" 
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-primary-400 hover:text-primary-300 underline mt-2 inline-block"
                      >
                        Download Tesseract OCR →
                      </a>
                    </div>
                  ) : null}
                  
                  <div className="mt-4 pt-4 border-t border-red-500/20">
                    <p className="text-xs text-red-400/80 mb-2">💡 Quick Solution:</p>
                    <button
                      onClick={() => {
                        setError(null)
                        setUploadedFile(null)
                        if (onSwitchToManual) {
                          onSwitchToManual()
                        }
                      }}
                      className="text-xs text-primary-400 hover:text-primary-300 underline flex items-center space-x-1 group"
                    >
                      <span>Use Manual Entry instead</span>
                      <span className="group-hover:translate-x-1 transition-transform">→</span>
                    </button>
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Processing Steps */}
        <AnimatePresence>
          {isLoading && processingStep && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="mt-6 flex items-center space-x-3 text-primary-400 bg-primary-500/10 border border-primary-500/20 rounded-xl p-4"
            >
              <Loader2 className="w-5 h-5 animate-spin flex-shrink-0" />
              <span className="text-sm font-medium">{processingStep}</span>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Submit Button */}
        <button
          onClick={handleSubmit}
          disabled={!uploadedFile || isLoading}
          className={`w-full mt-8 btn-primary py-4 text-lg ${
            !uploadedFile || isLoading ? 'opacity-50 cursor-not-allowed' : ''
          }`}
        >
          {isLoading ? (
            <span className="flex items-center justify-center">
              <Loader2 className="w-5 h-5 animate-spin mr-2" />
              Processing...
            </span>
          ) : (
            'Generate Solar Estimate'
          )}
        </button>

        {/* Supported Utilities */}
        <div className="mt-8 pt-6 border-t border-dark-800">
          <p className="text-center text-sm text-dark-500 mb-3">Supports bills from</p>
          <div className="flex flex-wrap justify-center gap-2 text-xs">
            {['MSEDCL', 'Tata Power', 'BSES', 'BESCOM', 'TNEB', 'CESC'].map((utility) => (
              <span
                key={utility}
                className="px-3 py-1 rounded-full bg-dark-800 text-dark-400"
              >
                {utility}
              </span>
            ))}
          </div>
        </div>
      </motion.div>
    </div>
  )
}

