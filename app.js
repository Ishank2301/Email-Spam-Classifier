const el = id => document.getElementById(id);
const result = el("result");
const buttons = document.querySelectorAll("button");
buttons.forEach(b => b.disabled = true);
const model = await fetch("./model.json").then(r => {
  if (!r.ok) throw Error("Model unavailable");
  return r.json();
}).catch(() => {
  result.textContent = "Could not load the model. Check your connection and reload.";
});
if (model) {
  buttons.forEach(b => b.disabled = false);
  result.textContent = "";
  setup(model);
}

function setup(model) {
  const message = el("message");
  const reset = () => { result.textContent = ""; };
  message.oninput = reset;
  el("clear").onclick = () => { message.value = ""; reset(); message.focus(); };
  el("example").onclick = () => {
    message.value = "Free prize! You have won cash. Claim your prize now!";
    el("run").click();
  };
  el("run").onclick = () => {
    const counts = new Map();
    for (const token of message.value.toLowerCase().match(/[a-z]{2,}/g) || []) {
      if (Object.hasOwn(model.terms, token)) counts.set(token, (counts.get(token) || 0) + 1);
    }
    let norm = 0, sum = 0;
    for (const [token, count] of counts) {
      const [idf, coefficient] = model.terms[token];
      norm += (count * idf) ** 2;
      sum += count * idf * coefficient;
    }
    if (!norm) {
      result.textContent = "Enter a message with more recognizable English words.";
      return;
    }
    const score = 1 / (1 + Math.exp(-model.bias - sum / Math.sqrt(norm)));
    result.textContent = (score >= .5 ? "Likely spam" : "Likely regular message")
      + " · spam score " + (score * 100).toFixed(1) + "%";
  };
}
