
import { useState } from 'react'
import './App.css'

function App() {
  const [language, setLanguage] = useState('Python')
  const [code, setCode] = useState(
    'import os\n\ndef calculate_sum(a, b):\n    return a + b\n\nprint(calculate_sum(10, 20))'
  )
  const [originalCode, setOriginalCode] = useState('')
  const [message, setMessage] = useState('')
  const [issues, setIssues] = useState([])
  const [qualityScore, setQualityScore] = useState(null)
  const [qualityStatus, setQualityStatus] = useState('')
  const [loading, setLoading] = useState(false)
  const [fixLoading, setFixLoading] = useState(false)

  const [reviewHistory, setReviewHistory] = useState(() => {
  return JSON.parse(localStorage.getItem('codeReviewHistory') || '[]')
})

  // CODE REVIEW FUNCTION
  const handleReview = async () => {
    if (!code.trim()) {
      setMessage('Please enter some code first.')
      setIssues([])
      setQualityScore(null)
      setQualityStatus('')
      return
    }

    setLoading(true)
    setMessage('')
    setIssues([])
    setQualityScore(null)
    setQualityStatus('')

    try {
      const response = await fetch('https://codemind-ai-1-shh8.onrender.com/review', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code: code,
          language: language,
        }),
      })

      if (!response.ok) {
  throw new Error('Backend server error. Please try again.')
}

      const data = await response.json()
      
      if (data.status === 'error') {
  throw new Error(data.message || 'Code review failed.')
}
      if (!response.ok) {
        throw new Error(data.detail || 'Something went wrong.')
      }

      if (data.status === 'error') {
        setMessage(data.message)
      } else {
        setMessage(data.message)
        setIssues(data.issues || [])
        setQualityScore(data.quality_score)
        setQualityStatus(data.quality_status || '')
      }
const newReview = {
  id: Date.now(),
  code: code,
  language: language,
  score: data.quality_score,
  status: data.quality_status,
  date: new Date().toLocaleString(),
}

setReviewHistory((prev) => {
  const updatedHistory = [newReview, ...prev]

  localStorage.setItem(
    'codeReviewHistory',
    JSON.stringify(updatedHistory)
  )

  return updatedHistory
})

    } catch (error) {
  setMessage(
    error.message || 'Something went wrong. Please try again.'
  )
} finally {
  setLoading(false)
}
  }

  // FIX CODE FUNCTION
  const handleFix = async () => {
  

    if (!code.trim()) {
      setMessage('Please enter some code first.')
      return
    }

    setFixLoading(true)
    setOriginalCode('')
    setMessage('')

    try {
      const response = await fetch('http://127.0.0.1:8000/fix', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code: code,
          language: language,
        }),
      })

      const data = await response.json()
      
  

      if (!response.ok || data.status === 'error') {
        setMessage(data.message || 'Unable to fix code.')
        return
      }
      setOriginalCode(code)
      
      setCode(data.fixed_code)
      setIssues([])
      setQualityScore(null)
      setQualityStatus('')
      setMessage(data.message)
    } catch {
      setMessage('Unable to connect to backend.')
    } finally {
      setFixLoading(false)
    }
  }
  
const handleDownload = () => {
  const blob = new Blob([code], {
    type: 'application/octet-stream',
  })

  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')

  link.href = url

  const extensions = {
    python: 'py',
    javascript: 'js',
    java: 'java',
    c: 'c',
    'c++': 'cpp',
    php: 'php',
  }

  const selectedLanguage = String(language || '').trim().toLowerCase()
  const extension = extensions[selectedLanguage] || 'txt'

  link.download = `fixed_code.${extension}`

  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)

  URL.revokeObjectURL(url)
}
const handleDeleteHistory = (id) => {
  const updatedHistory = reviewHistory.filter(
    (item) => item.id !== id
  )

  setReviewHistory(updatedHistory)

  localStorage.setItem(
    'codeReviewHistory',
    JSON.stringify(updatedHistory)
  )
}

const handleClearHistory = () => {
  const confirmClear = window.confirm(
    'Are you sure you want to delete all review history?'
  )

  if (confirmClear) {
    setReviewHistory([])
    localStorage.removeItem('codeReviewHistory')
  }
}

  return (
    <div className="app">
      <nav className="navbar">
        <h2 className="logo">
          CodeMind<span>AI</span>
        </h2>

        <div className="nav-links">
          <a href="#features">Features</a>
          <a href="#review">Code Review</a>
          <a href="#about">About</a>
        </div>

        <a href="#review" className="nav-button">
          Get Started
        </a>
      </nav>
      <main>
        <section className="hero">
          <p className="tagline">AI POWERED CODE INTELLIGENCE</p>

          <h1>
            Write Better Code.
            <br />
            <span>Build Smarter.</span>
          </h1>

          <p className="description">
            Detect bugs, improve code quality and get intelligent
            suggestions with your AI-powered coding assistant.
          </p>

          <div className="hero-buttons">
            <a href="#review" className="primary-btn">
              Start Code Review →
            </a>
            <a href="#features" className="secondary-btn">
              Explore Features
            </a>
          </div>
        </section>

        <section className="features" id="features">
          <h2>What CodeMind AI Can Do</h2>

          <div className="feature-grid">
            <div className="feature-card">
              <div className="feature-icon">🐞</div>
              <h3>Bug Detection</h3>
              <p>Identify potential bugs and coding issues.</p>
            </div>

            <div className="feature-card">
              <div className="feature-icon">🧠</div>
              <h3>AI Explanations</h3>
              <p>Understand issues with easy explanations.</p>
            </div>

            <div className="feature-card">
              <div className="feature-icon">⚡</div>
              <h3>Code Improvement</h3>
              <p>Get suggestions to write cleaner code.</p>
            </div>
          </div>
        </section>

        <section className="editor-section" id="review">
          <div className="editor-heading">
            <p className="tagline">YOUR CODING WORKSPACE</p>
            <h2>AI Code Review</h2>
            <p>Paste your code and prepare it for analysis.</p>
          </div>

          <div className="editor-box">
            <div className="editor-toolbar">
              <span>Code Editor</span>

              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
              >
                <option>Python</option>
                <option>C++</option>
                <option>C</option>
                <option>Java</option>
                <option>JavaScript</option>
                <option>PHP</option>
              </select>
            </div>

            <textarea
              className="code-input"
              value={code}
              onChange={(e) => {
                setCode(e.target.value)
                setMessage('')
                setIssues([])
                setQualityScore(null)
                setQualityStatus('')
              }}
              placeholder="Paste your code here..."
              spellCheck="false"
            />

            <div className="editor-footer">
              <span>Language: {language}</span>

              <button
                className="primary-btn"
                onClick={handleReview}
                disabled={loading || fixLoading}
              >
                {loading ? 'Reviewing...' : 'Review Code →'}
              </button>

              <button
                className="secondary-btn"
                onClick={handleFix}
                disabled={loading || fixLoading}
              >
                {fixLoading ? 'Applying Fix...' : 'Fix Code / Apply'}
              </button>

<button
  className="secondary-btn"
  onClick={handleDownload}
>
  Download Fixed Code ↓
</button>

            </div>

            {qualityScore !== null && (
              <div className="quality-score-card">
                <h3>Code Quality Score</h3>
                <h2>{qualityScore}/100</h2>
                <p>Quality Status: {qualityStatus}</p>
              </div>
            )}
            
{originalCode && (
  <div className="comparison-section">
    <h3>Code Comparison</h3>

    <div className="comparison-grid">
      <div className="comparison-card">
        <h4>Before Fix</h4>
        <pre>{originalCode}</pre>
      </div>

      <div className="comparison-card">
        <h4>After Fix</h4>
        <pre>{code}</pre>
      </div>
    </div>
  </div>
)}

            {message && (
              <div className="review-message">
                <h3>Review Result</h3>
                <p>{message}</p>

                {issues.length > 0 && (
                  <div className="issues-list">
                    <h4>Detected Issues: {issues.length}</h4>

                    {issues.map((issue, index) => (
                      <div className="issue-item" key={index}>
                        <strong>{issue.type}</strong>

                        <p>{issue.message}</p>

                        {issue.rule && (
                          <p>Rule: {issue.rule}</p>
                        )}

                        {issue.line != null && (
                          <p>Line: {issue.line}</p>
                        )}

                        {issue.column != null && (
                          <p>Column: {issue.column}</p>
                        )}

                        {issue.source && (
                          <p>Source: {issue.source}</p>
                        )}

                        {issue.suggestion && (
                          <p className="issue-suggestion">
                            <strong>Suggestion:</strong>{' '}
                            {issue.suggestion}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </section>
        
<section className="history-section" id="history">
  <h2>Code Review History</h2>

{reviewHistory.length > 0 && (
  <button
    className="secondary-btn"
    onClick={handleClearHistory}
  >
    Clear All History
  </button>
)}

  <p>Your previous code reviews and quality scores.</p>

  {reviewHistory.length === 0 ? (
    <p>No review history available yet.</p>
  ) : (
    <div className="history-list">
      {reviewHistory.map((item) => (
        <div className="history-card" key={item.id}>
          <h3>{item.language} Review</h3>
          <p>Quality Score: {item.score}/100</p>
          <p>Status: {item.status}</p>
          <p>Date: {item.date}</p>
          <button
            className="secondary-btn"
            
          >
            Load Code
          </button>

<button
  className="secondary-btn"
  onClick={() => handleDeleteHistory(item.id)}
>
  Delete
</button>

        </div>
      ))}
    </div>
  )}
</section>

        <section className="review-section" id="about">
          <h2>Code Better with CodeMind AI</h2>
          <p>Your coding assistant is here to help improve your code.</p>
        </section>
      </main>

      <footer>
        © 2026 CodeMind AI. Built with React and FastAPI.
      </footer>
    </div>
  )
}

export default App

