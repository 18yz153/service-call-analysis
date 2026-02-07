const transcriptEl = document.getElementById("transcript");
const analysisEl = document.getElementById("analysis");
const stageNavEl = document.getElementById("stageNav");
const summaryEl = document.getElementById("summary");
const callTypeBadge = document.getElementById("callTypeBadge");
const overallBadge = document.getElementById("overallBadge");

const formatTime = (ms) => {
  if (ms == null) return "--:--";
  const totalSeconds = Math.floor(ms / 1000);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
};

const coverageClass = (coverage) => {
  if (!coverage) return "partial";
  const val = coverage.toLowerCase();
  if (val.includes("yes") || val.includes("good")) return "good";
  if (val.includes("no") || val.includes("miss")) return "missed";
  return "partial";
};

const renderTranscript = (utterances, participants) => {
  transcriptEl.innerHTML = "";
  utterances.forEach((u) => {
    const msg = document.createElement("div");
    msg.className = `message speaker-${u.speaker}`;
    const speakerName = participants?.[u.speaker] || `Speaker ${u.speaker}`;
    msg.innerHTML = `
      <div class="meta">
        <span>${speakerName}</span>
        <span>${formatTime(u.start_ms)} - ${formatTime(u.end_ms)}</span>
      </div>
      <div class="text">${u.text}</div>
    `;
    transcriptEl.appendChild(msg);
  });
};

const renderSummary = (meta) => {
  summaryEl.innerHTML = `
    <p><strong>Summary:</strong> ${meta.summary}</p>
    <p><strong>Call type:</strong> ${meta.callType}</p>
    <p><strong>Overall assessment:</strong> ${meta.overallAssessment}</p>
  `;
  callTypeBadge.textContent = meta.callType || "Call Type";
  overallBadge.textContent = meta.overallAssessment || "Overall";
};

const renderStages = (stages) => {
  analysisEl.innerHTML = "";
  stageNavEl.innerHTML = "";

  stages.forEach((stage) => {
    const nav = document.createElement("a");
    nav.href = `#${stage.id}`;
    nav.textContent = stage.title;
    stageNavEl.appendChild(nav);

    const card = document.createElement("div");
    card.className = "stage-card";
    card.id = stage.id;

    const coverage = stage.coverage || "Partial";
    const badgeClass = coverageClass(coverage);

    const evidenceHtml = (stage.evidence || [])
      .map((e) => {
        const time = `${formatTime(e.start_ms)} - ${formatTime(e.end_ms)}`;
        return `<div class="evidence"><div class="small">${time}</div><div>${e.quote}</div></div>`;
      })
      .join("");

    const analysisList = (stage.analysis || [])
      .map((item) => `<li>${item}</li>`)
      .join("");

    const recList = (stage.recommendations || [])
      .map((item) => `<li>${item}</li>`)
      .join("");

    card.innerHTML = `
      <h3>${stage.title} <span class="coverage ${badgeClass}">${coverage}</span></h3>
      ${evidenceHtml}
      <div>
        <h4>Notes</h4>
        <ul>${analysisList}</ul>
      </div>
      <div>
        <h4>Recommendations</h4>
        <ul>${recList}</ul>
      </div>
    `;
    analysisEl.appendChild(card);
  });
};

const renderSales = (sales) => {
  if (!sales) return;
  const card = document.createElement("div");
  card.className = "stage-card";
  card.id = "sales-insights";

  const list = (items) => items.map((i) => `<li>${i}</li>`).join("");

  card.innerHTML = `
    <h3>Sales Insights</h3>
    <div>
      <h4>Signals</h4>
      <ul>${list(sales.signals || [])}</ul>
    </div>
    <div>
      <h4>What went well</h4>
      <ul>${list(sales.positives || [])}</ul>
    </div>
    <div>
      <h4>Missed opportunities</h4>
      <ul>${list(sales.missedOpportunities || [])}</ul>
    </div>
  `;
  analysisEl.appendChild(card);

  const nav = document.createElement("a");
  nav.href = "#sales-insights";
  nav.textContent = "Sales Insights";
  stageNavEl.appendChild(nav);
};

const loadData = async () => {
  const [utterancesRes, analysisRes] = await Promise.all([
    fetch("utterances_clean.json"),
    fetch("Analysis.json"),
  ]);

  if (!utterancesRes.ok || !analysisRes.ok) {
    throw new Error("HTTP error while loading JSON");
  }

  const [utterances, analysis] = await Promise.all([
    utterancesRes.json(),
    analysisRes.json(),
  ]);

  return { utterances, analysis };
};

loadData()
  .then(({ utterances, analysis }) => {
    renderTranscript(utterances, analysis.meta?.participants);
    renderSummary(analysis.meta || {});
    renderStages(analysis.stages || []);
    renderSales(analysis.salesInsights || null);
  })
  .catch((err) => {
    transcriptEl.innerHTML = `
      <div class="message">
        Failed to load data: ${err}<br/>
        If you opened index.html directly, use a local server (http://localhost) to load JSON files.
      </div>`;
  });
