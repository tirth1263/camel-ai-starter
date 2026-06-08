const sampleResults = [
  { provider: "OpenAI", model: "GPT-4O Mini", tps: 158.7 },
  { provider: "OpenAI", model: "GPT-4O", tps: 96.4 },
  { provider: "Nebius", model: "Kimi-K2-Instruct", tps: 142.3 },
  { provider: "Nebius", model: "Qwen3-Coder-480B-A35B-Instruct", tps: 112.6 },
  { provider: "Nebius", model: "GLM-4.5-Air", tps: 72.8 }
];

const providerSelect = document.querySelector("#provider-select");
const runsRange = document.querySelector("#runs-range");
const runsOutput = document.querySelector("#runs-output");
const commandRuns = document.querySelector("#command-runs");
const bars = document.querySelector("#bars");

function renderBars() {
  const provider = providerSelect.value;
  const filtered = sampleResults.filter((item) => provider === "all" || item.provider === provider);
  const max = Math.max(...filtered.map((item) => item.tps));

  bars.innerHTML = filtered
    .map((item) => {
      const color = item.provider === "OpenAI" ? "var(--cyan)" : "var(--amber)";
      const width = Math.max(18, Math.round((item.tps / max) * 100));
      return `
        <div class="bar-row">
          <div class="bar-meta">
            <span>${item.model}</span>
            <span>${item.tps.toFixed(1)}</span>
          </div>
          <div class="bar-track" aria-hidden="true">
            <div class="bar-fill" style="width:${width}%; background:${color};"></div>
          </div>
        </div>
      `;
    })
    .join("");
}

function updateRuns() {
  runsOutput.value = runsRange.value;
  runsOutput.textContent = runsRange.value;
  commandRuns.textContent = runsRange.value;
}

providerSelect.addEventListener("change", renderBars);
runsRange.addEventListener("input", updateRuns);

updateRuns();
renderBars();
