import { useState } from 'react'

// Set this to your deployed backend URL, or leave for local dev
const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function App() {
  const [file, setFile] = useState(null)
  const [docId, setDocId] = useState(null)
  const [docName, setDocName] = useState('')
  const [uploading, setUploading] = useState(false)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([]) // {role, content, sources}
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')

  async function handleUpload() {
    if (!file) return
    setUploading(true)
    setError('')
    try {
      const formData = new FormData()
      formData.append('file', file)

      const res = await fetch(`${API_BASE}/upload`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) throw new Error((await res.json()).detail || 'Upload failed')

      const data = await res.json()
      setDocId(data.doc_id)
      setDocName(data.filename)
      setMessages([])
    } catch (err) {
      setError(err.message)
    } finally {
      setUploading(false)
    }
  }

  async function handleAsk() {
    if (!question.trim() || !docId) return
    const userMsg = { role: 'user', content: question }
    setMessages((prev) => [...prev, userMsg])
    setQuestion('')
    setAsking(true)
    setError('')

    try {
      const res = await fetch(`${API_BASE}/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ doc_id: docId, question: userMsg.content }),
      })
      if (!res.ok) throw new Error('Failed to get an answer')

      const data = await res.json()
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: data.answer, sources: data.sources },
      ])
    } catch (err) {
      setError(err.message)
    } finally {
      setAsking(false)
    }
  }

  return (
    <div style={styles.page}>
      <div style={styles.container}>
        <h1 style={styles.title}>📚 AI Study Buddy</h1>
        <p style={styles.subtitle}>
          Upload a PDF, then ask questions grounded in its actual content (RAG).
        </p>

        <div style={styles.uploadBox}>
          <input
            type="file"
            accept="application/pdf"
            onChange={(e) => setFile(e.target.files[0])}
          />
          <button onClick={handleUpload} disabled={!file || uploading} style={styles.button}>
            {uploading ? 'Processing...' : 'Upload PDF'}
          </button>
          {docId && <span style={styles.docBadge}>✅ {docName} ready</span>}
        </div>

        {error && <div style={styles.error}>{error}</div>}

        <div style={styles.chatBox}>
          {messages.map((m, i) => (
            <div key={i} style={m.role === 'user' ? styles.userMsg : styles.botMsg}>
              <strong>{m.role === 'user' ? 'You' : 'Study Buddy'}:</strong> {m.content}
              {m.sources && m.sources.length > 0 && (
                <details style={styles.sources}>
                  <summary>Sources used ({m.sources.length})</summary>
                  {m.sources.map((s, idx) => (
                    <p key={idx} style={styles.sourceChunk}>
                      {s.slice(0, 200)}...
                    </p>
                  ))}
                </details>
              )}
            </div>
          ))}
        </div>

        <div style={styles.inputRow}>
          <input
            style={styles.input}
            placeholder={docId ? 'Ask a question about the document...' : 'Upload a PDF first'}
            value={question}
            disabled={!docId}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleAsk()}
          />
          <button onClick={handleAsk} disabled={!docId || asking} style={styles.button}>
            {asking ? 'Thinking...' : 'Ask'}
          </button>
        </div>
      </div>
    </div>
  )
}

const styles = {
  page: { minHeight: '100vh', background: '#f4f6f8', padding: '2rem' },
  container: { maxWidth: 700, margin: '0 auto', background: '#fff', borderRadius: 12, padding: '2rem', boxShadow: '0 2px 10px rgba(0,0,0,0.08)' },
  title: { margin: 0 },
  subtitle: { color: '#666', marginTop: 4 },
  uploadBox: { display: 'flex', alignItems: 'center', gap: 12, margin: '1.5rem 0', flexWrap: 'wrap' },
  button: { background: '#4f46e5', color: '#fff', border: 'none', padding: '8px 16px', borderRadius: 6, cursor: 'pointer' },
  docBadge: { color: '#16a34a', fontWeight: 500 },
  error: { color: '#dc2626', marginBottom: 12 },
  chatBox: { minHeight: 200, maxHeight: 400, overflowY: 'auto', border: '1px solid #e5e7eb', borderRadius: 8, padding: 12, marginBottom: 12 },
  userMsg: { textAlign: 'right', margin: '8px 0' },
  botMsg: { textAlign: 'left', margin: '8px 0', background: '#f9fafb', padding: 8, borderRadius: 6 },
  sources: { fontSize: 12, color: '#666', marginTop: 6 },
  sourceChunk: { fontSize: 12, background: '#eef2ff', padding: 6, borderRadius: 4 },
  inputRow: { display: 'flex', gap: 8 },
  input: { flex: 1, padding: '8px 12px', borderRadius: 6, border: '1px solid #d1d5db' },
}
