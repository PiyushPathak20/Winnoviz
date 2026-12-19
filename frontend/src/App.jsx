import { useCallback, useEffect, useMemo, useState } from 'react'
import { Activity, AlertCircle, ArrowUpRight, CheckCircle2, Clock3, Inbox, RefreshCw, Send, Sparkles } from 'lucide-react'
import { api } from './api'

const emptyForm = { name: '', email: '', phone: '', message: '' }
const statuses = ['New', 'Reviewed', 'Resolved']
const categories = ['Sales', 'Support', 'Appointment', 'Billing', 'Spam', 'Needs Manual Review']

function Badge({ children, kind = '' }) {
  return <span className={`badge ${kind}`}>{children}</span>
}

export default function App() {
  const [form, setForm] = useState(emptyForm)
  const [items, setItems] = useState([])
  const [statusFilter, setStatusFilter] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setItems(await api.list({ status: statusFilter, category: categoryFilter }))
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }, [statusFilter, categoryFilter])

  useEffect(() => { load() }, [load])

  const counts = useMemo(() => ({
    total: items.length,
    new: items.filter(x => x.status === 'New').length,
    high: items.filter(x => x.urgency === 'High').length
  }), [items])

  function change(field, value) {
    setForm(current => ({ ...current, [field]: value }))
  }

  async function submit(e) {
    e.preventDefault()
    setSubmitting(true)
    setError('')
    setNotice('')
    try {
      const created = await api.create(form)
      setForm(emptyForm)
      setNotice(`Inquiry #${created.id} saved and triaged successfully.`)
      await load()
    } catch (e) {
      setError(e.message)
    } finally {
      setSubmitting(false)
    }
  }

  async function updateStatus(id, status) {
    setError('')
    try {
      await api.updateStatus(id, status)
      await load()
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="#"><span className="brand-icon"><Sparkles size={19}/></span><span>triage<span className="brand-light">hub</span></span></a>
        <div className="top-meta"><span className="live-dot"/> AI support workspace <span className="avatar">A</span></div>
      </header>

      <section className="hero">
        <div>
          <div className="eyebrow"><span/> CUSTOMER OPERATIONS</div>
          <h1>Smart Support<br/><em>& Lead Triage Hub</em></h1>
          <p>Every inquiry, understood and prioritized. Let AI handle the first read so your team can focus on what matters.</p>
        </div>
        <div className="hero-art"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="hero-core"><Sparkles size={34}/></div><span className="float-tag tag-a">AI triage</span><span className="float-tag tag-b">Priority ready</span></div>
      </section>

      <section className="stats">
        <div className="stat"><span className="stat-icon"><Inbox size={18}/></span><div><small>INBOX ITEMS</small><strong>{counts.total}</strong></div></div>
        <div className="stat"><span className="stat-icon amber"><Clock3 size={18}/></span><div><small>NEW INQUIRIES</small><strong>{counts.new}</strong></div></div>
        <div className="stat"><span className="stat-icon rose"><AlertCircle size={18}/></span><div><small>HIGH PRIORITY</small><strong>{counts.high}</strong></div></div>
        <div className="stat"><span className="stat-icon green"><Activity size={18}/></span><div><small>WORKSPACE</small><strong className="healthy">Active</strong></div></div>
      </section>

      {error && <div className="alert error"><AlertCircle size={17}/>{error}</div>}
      {notice && <div className="alert success"><CheckCircle2 size={17}/>{notice}</div>}

      <section className="content-grid">
        <aside className="panel form-panel">
          <div className="panel-heading"><div><span className="section-kicker">NEW MESSAGE</span><h2>Submit an inquiry</h2></div><span className="heading-icon"><Send size={18}/></span></div>
          <p className="muted">Add a customer message and AI will classify it automatically.</p>
          <form onSubmit={submit}>
            <label>Customer name<input required maxLength="120" value={form.name} onChange={e => change('name', e.target.value)} placeholder="e.g. Rahul Sharma"/></label>
            <label>Email address<input required type="email" value={form.email} onChange={e => change('email', e.target.value)} placeholder="rahul@example.com"/></label>
            <label>Phone number<input required minLength="5" value={form.phone} onChange={e => change('phone', e.target.value)} placeholder="+91 98765 43210"/></label>
            <label>Customer message<textarea required minLength="5" maxLength="5000" rows="5" value={form.message} onChange={e => change('message', e.target.value)} placeholder="Tell us what the customer needs help with..."/></label>
            <button className="primary-btn" disabled={submitting}>{submitting ? 'Processing inquiry...' : <>Analyze & submit <ArrowUpRight size={17}/></>}</button>
          </form>
          <div className="privacy-note"><Sparkles size={14}/> AI-generated insights are suggestions for your team.</div>
        </aside>

        <section className="panel inbox-panel">
          <div className="inbox-heading"><div><span className="section-kicker">YOUR WORKSPACE</span><h2>Inquiry inbox <span className="count-pill">{items.length}</span></h2></div><button className="icon-btn" onClick={load} title="Refresh"><RefreshCw size={17}/></button></div>
          <div className="filters">
            <select value={statusFilter} onChange={e => setStatusFilter(e.target.value)}><option value="">All statuses</option>{statuses.map(s => <option key={s}>{s}</option>)}</select>
            <select value={categoryFilter} onChange={e => setCategoryFilter(e.target.value)}><option value="">All categories</option>{categories.map(c => <option key={c}>{c}</option>)}</select>
          </div>
          {loading ? <div className="empty"><RefreshCw className="spin"/> Loading inquiries...</div> : items.length === 0 ? <div className="empty"><Inbox size={30}/><strong>Your inbox is clear</strong><span>Submit a sample inquiry to see AI triage in action.</span></div> : (
            <div className="inquiry-list">
              {items.map(item => <article className="inquiry-card" key={item.id}>
                <div className="card-top"><div className="person"><span className="person-avatar">{item.name.trim().charAt(0).toUpperCase()}</span><div><strong>{item.name}</strong><small>{item.email} · {item.phone}</small></div></div><Badge kind={item.urgency.toLowerCase()}>{item.urgency} urgency</Badge></div>
                <p className="message">{item.message}</p>
                <div className="ai-result"><div className="ai-label"><Sparkles size={14}/> AI ANALYSIS</div><div className="result-tags"><Badge>{item.category}</Badge><small>{new Date(item.created_at).toLocaleString()}</small></div><p><strong>Summary:</strong> {item.summary}</p><p><strong>Suggested reply:</strong> {item.suggested_reply}</p></div>
                <div className="card-bottom"><label className="status-control">Status <select value={item.status} onChange={e => updateStatus(item.id, e.target.value)}>{statuses.map(s => <option key={s}>{s}</option>)}</select></label><span className="ticket-id">INQ-{String(item.id).padStart(4, '0')}</span></div>
              </article>)}
            </div>
          )}
        </section>
      </section>
      <footer>TRIAGEHUB <span>·</span> Built for thoughtful customer support</footer>
    </main>
  )
}
