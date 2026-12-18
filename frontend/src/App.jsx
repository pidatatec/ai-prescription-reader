import { useRef, useState } from 'react'

const empty = () => ({ patient_name: '', prescription_date: '', doctor_name: '', diagnosis_or_notes: '', medicines: [], follow_up_instructions: '', additional_notes: '', source_text: '', uncertain_fields: [] })
const fields = [['patient_name', 'Patient name'], ['prescription_date', 'Prescription date'], ['doctor_name', 'Doctor name'], ['diagnosis_or_notes', 'Diagnosis / clinical notes'], ['follow_up_instructions', 'Follow-up instructions'], ['additional_notes', 'Additional notes']]
const medFields = [['name', 'Medicine name'], ['strength', 'Strength'], ['dosage', 'Dosage'], ['frequency', 'Frequency'], ['duration', 'Duration'], ['route', 'Route'], ['instructions', 'Instructions'], ['source_text', 'Visible source text']]

export default function App() {
  const input = useRef(null)
  const [file, setFile] = useState(null), [preview, setPreview] = useState(''), [data, setData] = useState(null), [busy, setBusy] = useState(''), [error, setError] = useState(''), [reviewed, setReviewed] = useState(false)
  function choose(f) { if (!f) return; setFile(f); setPreview(URL.createObjectURL(f)); setData(null); setReviewed(false); setError('') }
  async function extract() {
    if (!file) return
    setBusy('extract'); setError('')
    const form = new FormData(); form.append('file', file)
    try { const res = await fetch('/api/prescriptions/extract', { method: 'POST', body: form }); if (!res.ok) throw new Error((await res.json()).detail || 'Extraction failed.'); setData(await res.json()); setReviewed(false) }
    catch (e) { setError(e.message || 'Could not reach the server. Start the backend and try again.') }
    finally { setBusy('') }
  }
  function update(key, value) { setData(d => ({ ...d, [key]: value })); setReviewed(false) }
  function updateMed(index, key, value) { setData(d => ({ ...d, medicines: d.medicines.map((m, i) => i === index ? { ...m, [key]: value } : m) })); setReviewed(false) }
  function addMed() { update('medicines', [...data.medicines, { name: '', strength: '', dosage: '', frequency: '', duration: '', route: '', instructions: '', source_text: '', uncertain_fields: [] }]) }
  async function download(kind) {
    if (!reviewed) return
    setBusy(kind); setError('')
    try { const res = await fetch(`/api/prescriptions/export/${kind}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ prescription: data, reviewed }) }); if (!res.ok) throw new Error((await res.json()).detail || 'Export failed.'); const blob = await res.blob(); const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href = url; a.download = `prescription-transcription.${kind}`; a.click(); URL.revokeObjectURL(url) }
    catch (e) { setError(e.message || 'Could not create the document.') }
    finally { setBusy('') }
  }
  function reset() { setFile(null); setPreview(''); setData(null); setError(''); setReviewed(false); if (input.current) input.current.value = '' }
  return <main className="shell">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark">✳</span> clear<span>script</span></a><span className="private"><i /> Private workspace</span></header>
    <section className="hero" id="top"><div className="eyebrow">PRESCRIPTION TRANSCRIPTION, MADE CLEAR</div><h1>Understand what’s<br /><em>written down.</em></h1><p>Turn a prescription image into a clear, editable transcription. Every detail stays yours to review.</p></section>
    <section className="safety"><span className="safety-icon">＋</span><div><strong>A careful second look, never a substitute.</strong><p>AI can misread handwriting. Verify every medicine and instruction with the original and an authorized healthcare professional before use.</p></div></section>
    <section className="workspace">
      <div className="section-heading"><span className="step">01</span><div><h2>Start with a prescription</h2><p>Upload a clear image to begin.</p></div></div>
      <div className="upload-layout">
        <div className={`dropzone ${file ? 'has-file' : ''}`} onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); choose(e.dataTransfer.files[0]) }} onClick={() => input.current?.click()} role="button" tabIndex="0" onKeyDown={e => e.key === 'Enter' && input.current?.click()}>
          <input ref={input} type="file" accept="image/jpeg,image/png,image/webp,.jpg,.jpeg,.png,.webp" hidden onChange={e => choose(e.target.files[0])} />
          {preview ? <img src={preview} className="preview" alt="Prescription preview" /> : <><span className="upload-icon">↑</span><strong>Drop your image here</strong><span className="muted">or <u>browse files</u></span><small>JPG, PNG or WEBP · up to 12 MB</small></>}
        </div>
        <div className="upload-side"><span className="side-label">YOUR SOURCE</span><h3>{file ? file.name : 'One clear image is all you need.'}</h3><p>{file ? 'Check the image is readable and the full prescription is visible.' : 'For best results, use good lighting and include the entire prescription in frame.'}</p><button className="primary" disabled={!file || !!busy} onClick={extract}>{busy === 'extract' ? <><span className="spinner" /> Reading carefully…</> : '✳  Extract prescription'}</button></div>
      </div>
      {error && <div className="error" role="alert">{error}</div>}
    </section>
    {data && <section className="workspace results">
      <div className="section-heading"><span className="step">02</span><div><h2>Review the transcription</h2><p>Correct anything that needs attention before exporting.</p></div></div>
      <div className="notice"><span>!</span><p><strong>Some handwriting may be unclear.</strong> Anything uncertain is marked below. Compare all details with the original.</p></div>
      <div className="form-grid">{fields.map(([key, label]) => <label className="field" key={key}><span>{label}{data.uncertain_fields?.includes(key) && <b className="flag">Verify</b>}</span><textarea rows={key.includes('notes') || key.includes('follow') ? 3 : 1} value={data[key] || ''} placeholder="Not visible / not provided" onChange={e => update(key, e.target.value)} /></label>)}</div>
      <div className="medicines-head"><h3>Medicines <span>{data.medicines.length}</span></h3><button className="text-button" onClick={addMed}>＋ Add a medicine</button></div>
      {data.medicines.map((med, i) => <article className="medicine-card" key={i}><div className="medicine-title"><strong>Medicine {i + 1}</strong>{med.uncertain_fields?.length > 0 && <span className="flag">Check: {med.uncertain_fields.join(', ')}</span>}</div><div className="medicine-grid">{medFields.map(([key, label]) => <label className="field" key={key}><span>{label}{med.uncertain_fields?.includes(key) && <b className="flag">Verify</b>}</span><input value={med[key] || ''} placeholder="Not visible / not provided" onChange={e => updateMed(i, key, e.target.value)} /></label>)}</div><button className="remove" onClick={() => update('medicines', data.medicines.filter((_, j) => i !== j))}>Remove medicine</button></article>)}
      <label className="field source"><span>Full visible text <small>As interpreted from the image</small></span><textarea rows={4} value={data.source_text || ''} onChange={e => update('source_text', e.target.value)} placeholder="No source transcription available" /></label>
      <label className="review-check"><input type="checkbox" checked={reviewed} onChange={e => setReviewed(e.target.checked)} /><span>I reviewed this transcription against the original and confirmed it with an authorized healthcare professional.</span></label>
      <div className="export-row"><div><strong>Ready when you are.</strong><p>Exports are labeled as AI-transcribed and require verification.</p></div><div className="export-buttons"><button className="secondary" disabled={!reviewed || !!busy} onClick={() => download('txt')}>{busy === 'txt' ? 'Preparing…' : '↓  Download TXT'}</button><button className="primary" disabled={!reviewed || !!busy} onClick={() => download('docx')}>{busy === 'docx' ? 'Preparing…' : '↓  Download DOCX'}</button></div></div>
      <button className="start-over" onClick={reset}>Start a new prescription ↗</button>
    </section>}
    <footer><span>clearscript</span><span>Thoughtful transcription. Human verification.</span></footer>
  </main>
}
