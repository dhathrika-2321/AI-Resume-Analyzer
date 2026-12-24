
import { useState } from 'react'
import './App.css'

function App() {
  const [resume, setResume] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const [error, setError] = useState('')

  function handleFileChange(event) {
    const file = event.target.files[0]

    if (file && file.type !== 'application/pdf') {
      alert('Please upload a PDF file only.')
      event.target.value = ''
      return
    }

    setResume(file || null)
    setAnalysis(null)
    setError('')
  }

  async function handleAnalyze() {
    if (!resume || !jobDescription.trim()) return

    setLoading(true)
    setAnalysis(null)
    setError('')

    try {
      const formData = new FormData()
      formData.append('resume', resume)
      formData.append('job_description', jobDescription)

      const response = await fetch(
        'https://resumeai-backend-rlaq.onrender.com/api/analyze-resume',
        {
          method: 'POST',
          body: formData
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || 'Analysis failed.')
      }

      setAnalysis(data.analysis)

    } catch (err) {
      setError(err.message || 'Unable to connect to the backend.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="navbar">
        <h2>ResumeAI</h2>
        <nav>
          <a href="#home">Home</a>
          <a href="#analyze">Analyze Resume</a>
          <a href="#about">About</a>
        </nav>
        <a href="#analyze" className="nav-button">Get Started</a>
      </header>

      <main className="hero" id="home">
        <div className="hero-content">
          <span className="tag">AI-POWERED CAREER ASSISTANT</span>
          <h1>Make Your Resume <span>Stand Out.</span></h1>
          <p>
            Analyze your resume, discover missing skills, and get
            personalized recommendations to improve your chances
            of getting hired.
          </p>
          <a href="#analyze" className="primary-button">
            Analyze My Resume →
          </a>
        </div>

        <div className="hero-card">
          <div className="document-icon">📄</div>
          <h3>Smart Resume Analysis</h3>
          <p>Upload your resume and let AI identify your strengths.</p>
          <div className="score">
            <strong>AI</strong>
            <span>Powered Resume Analysis</span>
          </div>
        </div>
      </main>

      <section className="features" id="about">
        <h2>Everything You Need to Improve Your Resume</h2>
        <div className="feature-grid">
          <article>
            <span>📊</span>
            <h3>Resume Scoring</h3>
            <p>Understand how well your resume is structured.</p>
          </article>
          <article>
            <span>🎯</span>
            <h3>Job Matching</h3>
            <p>Compare your resume against a job description.</p>
          </article>
          <article>
            <span>💡</span>
            <h3>AI Suggestions</h3>
            <p>Discover missing skills and improvement tips.</p>
          </article>
        </div>
      </section>

      <section className="analyze" id="analyze">
        <h2>Analyze Your Resume</h2>
        <p>Upload your PDF resume and add the job description.</p>

        <div className="upload-box">
          <div className="upload-icon">📂</div>
          <h3>Upload Your Resume</h3>
          <p>PDF format only</p>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={handleFileChange}
          />

          {resume && (
            <div className="file-info">
              <span>📄 {resume.name}</span>
              <button onClick={() => setResume(null)}>Remove</button>
            </div>
          )}
        </div>

        <div className="job-box">
          <h3>Job Description</h3>
          <textarea
            placeholder="Paste the job description here..."
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
          />
        </div>

        <button
          className="primary-button analyze-button"
          disabled={!resume || !jobDescription.trim() || loading}
          onClick={handleAnalyze}
        >
          {loading ? 'Analyzing with AI...' : 'Analyze Resume →'}
        </button>

        {error && <p style={{ color: 'red' }}>{error}</p>}

        {analysis && (
          <div className="analysis-results">
            <h2>AI Analysis Results</h2>

            <h3>Resume Match Score</h3>
            <div className="score">
              <strong>{analysis.match_score}%</strong>
              <span>Job Description Match</span>
            </div>

            <h3>Summary</h3>
            <p>{analysis.summary}</p>

            <h3>Matching Skills</h3>
            <ul>
              {analysis.matching_skills?.map((skill, index) => (
                <li key={index}>✅ {skill}</li>
              ))}
            </ul>

            <h3>Missing Skills</h3>
            <ul>
              {analysis.missing_skills?.map((skill, index) => (
                <li key={index}>⚠️ {skill}</li>
              ))}
            </ul>

            <h3>Improvement Suggestions</h3>
            <ul>
              {analysis.suggestions?.map((suggestion, index) => (
                <li key={index}>{suggestion}</li>
              ))}
            </ul>
          </div>
        )}
      </section>

      <footer>© 2026 ResumeAI. Built with React.</footer>
    </div>
  )
}

export default App
