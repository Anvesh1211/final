import { useState } from 'react'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import Navbar from './components/Navbar'
import Hero from './components/Hero'
import UploadSection from './components/UploadSection'
import ManualInput from './components/ManualInput'
import Results from './components/Results'
import Features from './components/Features'
import Footer from './components/Footer'
import LoginModal from './components/LoginModal'

const router = createBrowserRouter(
  [{ path: '*', element: <AppContent /> }],
  {
    future: {
      v7_startTransition: true,
      v7_relativeSplatPath: true,
    },
  }
)

function App() {
  return <RouterProvider router={router} />
}

function AppContent() {
  const [estimationResult, setEstimationResult] = useState(null)
  const [reportData, setReportData] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('upload')
  const [showAuthModal, setShowAuthModal] = useState(false)

  const handleEstimationComplete = (result, report) => {
    setEstimationResult(result)
    setReportData(report)
  }

  const handleReset = () => {
    setEstimationResult(null)
    setReportData(null)
    setActiveTab('upload')
  }

  return (
    <>
      <div className="min-h-screen bg-dark-950 text-white overflow-x-hidden">
        {/* Background effects */}
        <div className="fixed inset-0 bg-hero-pattern opacity-30 pointer-events-none" />
        <div className="fixed top-0 left-1/4 w-96 h-96 bg-primary-500/20 rounded-full blur-[128px] pointer-events-none" />
        <div className="fixed bottom-0 right-1/4 w-96 h-96 bg-emerald-500/10 rounded-full blur-[128px] pointer-events-none" />
        
        <Navbar onLoginClick={() => setShowAuthModal(true)} />
        
        <main className="relative">
          {!estimationResult ? (
            <>
              <Hero />
              
              <section id="estimate" className="py-20 px-4">
                <div className="max-w-6xl mx-auto">
                  {/* Tab Navigation */}
                  <div className="flex justify-center mb-12">
                    <div className="inline-flex bg-dark-800/50 p-1.5 rounded-xl border border-dark-700">
                      <button
                        onClick={() => setActiveTab('upload')}
                        className={`px-8 py-3 rounded-lg font-medium transition-all duration-300 ${
                          activeTab === 'upload'
                            ? 'bg-primary-500 text-white shadow-lg shadow-primary-500/25'
                            : 'text-dark-300 hover:text-white'
                        }`}
                      >
                        Upload Bill
                      </button>
                      <button
                        onClick={() => setActiveTab('manual')}
                        className={`px-8 py-3 rounded-lg font-medium transition-all duration-300 ${
                          activeTab === 'manual'
                            ? 'bg-primary-500 text-white shadow-lg shadow-primary-500/25'
                            : 'text-dark-300 hover:text-white'
                        }`}
                      >
                        Manual Entry
                      </button>
                    </div>
                  </div>

                  {/* Content */}
                  <div className="animate-in">
                    {activeTab === 'upload' ? (
                      <UploadSection
                        onComplete={handleEstimationComplete}
                        isLoading={isLoading}
                        setIsLoading={setIsLoading}
                        onSwitchToManual={() => setActiveTab('manual')}
                      />
                    ) : (
                      <ManualInput
                        onComplete={handleEstimationComplete}
                        isLoading={isLoading}
                        setIsLoading={setIsLoading}
                      />
                    )}
                  </div>
                </div>
              </section>

              <Features />
            </>
          ) : (
            <Results
              result={estimationResult}
              report={reportData}
              onReset={handleReset}
            />
          )}
        </main>

        <Footer />
        <LoginModal open={showAuthModal} onClose={() => setShowAuthModal(false)} />
      </div>
    </>
  )
}

export default App

