const el = id => document.getElementById(id)
const result = el('result')
result.textContent = ''
let current
async function predict(input, format) {
  current?.abort()
  const signal = (current = new AbortController()).signal
  const timeout = setTimeout(() => {
    if (!signal.aborted) {
      current.abort()
      result.textContent = 'Request timed out. Please retry.'
    }
  }, 15000)
  result.textContent = 'Classifying…'
  try {
    const res = await fetch('/api/predict', {method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(input),signal})
    if (signal.aborted) return
    if (res.status === 422) { result.textContent = 'No supported English words found. No safety assessment was made.'; return }
    if (!res.ok) throw Error()
    const payload = await res.json()
    if (!signal.aborted) result.textContent = format(payload)
  } catch {
    if (!signal.aborted) result.textContent = 'Classifier unavailable. Please try again.'
  } finally {
    clearTimeout(timeout)
  }
}
const message = el('message')
message.oninput = () => { current?.abort(); result.textContent='' }
el('clear').onclick = () => {message.value=''; message.oninput(); message.focus()}
el('run').onclick = () => {
  if (!message.value.trim() || message.value.length > 4000) {
    message.oninput()
    result.textContent = 'Enter 1 to 4,000 characters.'
    return
  }
  predict({message:message.value}, r =>
  (r.score >= .5 ? 'Likely spam' : 'Likely regular message') + ' · spam score ' + (100*r.score).toFixed(1)+'%')
}
