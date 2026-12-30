const el = id => document.getElementById(id)
const result = el('result')
result.textContent = ''
let current
async function predict(input, format) {
  current?.abort()
  const signal = (current = new AbortController()).signal
  result.textContent = 'Classifying…'
  try {
    const res = await fetch('/api/predict', {method:'POST', headers:{'Content-Type':'application/json'},body:JSON.stringify(input),signal})
    if (res.status === 422) { result.textContent = 'Check the input and try again.'; return }
    if (!res.ok) throw Error()
    result.textContent = format(await res.json())
  } catch {
    if (!signal.aborted) result.textContent = 'Classifier unavailable. Please try again.'
  }
}
const message = el('message')
message.oninput = () => { current?.abort(); result.textContent='' }
el('clear').onclick = () => {message.value=''; message.oninput(); message.focus()}
el('run').onclick = () => predict({message:message.value}, r =>
  (r.score >= .5 ? 'Likely spam' : 'Likely regular message') + ' · spam score ' + (100*r.score).toFixed(1)+'%')
