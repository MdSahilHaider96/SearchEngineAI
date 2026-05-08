import { useState, FormEvent } from 'react'

interface ResearchState {
  search_result?: string
  scraped_content?: string
  report?: string
  feedback?: string
}

function App() {
  const [topic, setTopic] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ResearchState | null>(null)

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setResult(null)

    if (!topic.trim()) {
      setError('Please enter a topic to research.')
      return
    }

    setLoading(true)

    try {
      const response = await fetch('http://localhost:8000/research', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ topic }),
      })

      if (!response.ok) {
        const errorPayload = await response.json().catch(() => null)
        throw new Error(errorPayload?.detail || 'API request failed')
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page-shell">
      <div className="hero-panel">
        <div>
          <span className="eyebrow">AI Research Dashboard</span>
          <h1>Ask a topic, get research, analysis, and critique.</h1>
          <p>
            Enter a research topic and the backend will run the search, scrape the best result,
            generate a report, and summarize the feedback for you.
          </p>
        </div>
        <div className="hero-actions">
          <form onSubmit={handleSubmit} className="search-form">
            <label htmlFor="topic-input">Research topic</label>
            <input
              id="topic-input"
              type="text"
              value={topic}
              onChange={(event) => setTopic(event.target.value)}
              placeholder="e.g. AirBudget customer support"
            />
            <button type="submit" disabled={loading}>
              {loading ? 'Processing...' : 'Start research'}
            </button>
          </form>

          <div className="status-cards">
            <div>
              <strong>Backend:</strong>
              <span>{loading ? 'Running' : 'Ready'}</span>
            </div>
            <div>
              <strong>Model:</strong>
              <span>Gemini</span>
            </div>
          </div>
        </div>
      </div>

      {error && <div className="toast error-toast">{error}</div>}

      {result && (
        <div className="result-grid">
          <article className="result-card result-card--large">
            <div className="card-heading">
              <div>
                <h2>Generated Report</h2>
                <p>AI-written summary of the collected research.</p>
              </div>
            </div>
            <pre>{result.report || 'No report returned.'}</pre>
          </article>
        </div>
      )}
    </div>
  )
}

export default App
