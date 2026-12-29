async function loadAll() {
  const [episodes, mc, financials, industries, pitches] = await Promise.all([
    fetch("data/episodes.json").then((r) => r.json()),
    fetch("data/middle_class_verified.json").then((r) => r.json()),
    fetch("data/financial_claims.json").then((r) => r.json()),
    fetch("data/industry_coverage.json").then((r) => r.json()),
    fetch("data/future_pitches.json").then((r) => r.json()),
  ]);

  const totalViews = episodes.reduce((a, e) => a + (e.view_count || 0), 0);
  const totalHrs = episodes.reduce((a, e) => a + (e.duration_sec || 0), 0) / 3600;
  const totalWords = episodes.reduce((a, e) => a + (e.word_count || 0), 0);
  const guestClaims = mc.filter((m) => m.is_guest).length;

  const kpis = [
    { val: episodes.length, lbl: "Full Podcast Episodes" },
    { val: `${totalHrs.toFixed(1)} hrs`, lbl: "Total Runtime" },
    { val: `${(totalViews / 1e6).toFixed(1)}M`, lbl: "Total YouTube Views" },
    { val: `${(totalWords / 1e6).toFixed(2)}M`, lbl: "Spoken Words Indexed" },
    { val: `${guestClaims} (+Host)`, lbl: "Middle-Class Upbringing Claims" },
    { val: financials.length, lbl: "Financial & Valuation Claims" },
  ];
  document.getElementById("kpis").innerHTML = kpis
    .map((k) => `<div class="kpi"><div class="val">${k.val}</div><div class="lbl">${k.lbl}</div></div>`)
    .join("");

  // Middle class cards
  const renderMc = (q = "") => {
    const ql = q.toLowerCase();
    const list = mc.filter(
      (m) =>
        m.speaker.toLowerCase().includes(ql) ||
        m.role_company.toLowerCase().includes(ql) ||
        m.exact_quote.toLowerCase().includes(ql) ||
        m.notable_detail.toLowerCase().includes(ql)
    );
    document.getElementById("mc-cards").innerHTML = list
      .map(
        (m) => `
      <div class="card">
        <div class="card-top">
          <div>
            <strong>${m.speaker}</strong>
            <div class="detail">${m.role_company}</div>
          </div>
          <span class="pill">${m.claim_tier}</span>
        </div>
        <div class="quote">"${m.exact_quote}"</div>
        <div class="detail">${m.notable_detail}</div>
        <div class="detail">
          <a href="${m.youtube_url}" target="_blank" rel="noopener">${m.episode_title} @ ${m.timestamp} ↗</a>
        </div>
      </div>`
      )
      .join("");
  };
  renderMc();
  document.getElementById("mc-search").addEventListener("input", (e) => renderMc(e.target.value));

  // Series pills
  const counts = {};
  episodes.forEach((e) => (counts[e.series] = (counts[e.series] || 0) + 1));
  document.getElementById("series-pills").innerHTML = Object.entries(counts)
    .map(([s, c]) => `<span class="pill">${s}: ${c}</span>`)
    .join("");

  // Episodes table
  const renderEps = () => {
    const q = document.getElementById("ep-search").value.toLowerCase();
    const sort = document.getElementById("ep-sort").value;
    const list = episodes
      .filter((e) => e.title.toLowerCase().includes(q) || e.series.toLowerCase().includes(q))
      .sort((a, b) => {
        if (sort === "views") return (b.view_count || 0) - (a.view_count || 0);
        if (sort === "date") return (b.upload_date || "").localeCompare(a.upload_date || "");
        if (sort === "duration") return (b.duration_sec || 0) - (a.duration_sec || 0);
        return (b.word_count || 0) - (a.word_count || 0);
      });
    document.getElementById("ep-tbody").innerHTML = list
      .map(
        (e) => `
      <tr>
        <td><a href="${e.url}" target="_blank" rel="noopener">${e.title}</a></td>
        <td><span class="pill">${e.series}</span></td>
        <td>${e.duration_str}</td>
        <td>${(e.view_count || 0).toLocaleString()}</td>
        <td>${(e.word_count || 0).toLocaleString()}</td>
        <td>${e.middle_class_mentions}</td>
      </tr>`
      )
      .join("");
  };
  renderEps();
  document.getElementById("ep-search").addEventListener("input", renderEps);
  document.getElementById("ep-sort").addEventListener("change", renderEps);

  // Financials table
  const renderFin = (q = "") => {
    const ql = q.toLowerCase();
    const list = financials
      .filter(
        (f) =>
          f.metric_value.toLowerCase().includes(ql) ||
          f.episode_title.toLowerCase().includes(ql) ||
          f.context.toLowerCase().includes(ql)
      )
      .slice(0, 80);
    document.getElementById("fin-tbody").innerHTML = list
      .map(
        (f) => `
      <tr>
        <td><strong>${f.metric_value}</strong></td>
        <td>${f.episode_title}</td>
        <td><a href="${f.youtube_url}" target="_blank" rel="noopener">${f.timestamp} ↗</a></td>
        <td class="detail">${f.context}</td>
      </tr>`
      )
      .join("");
  };
  renderFin();
  document.getElementById("fin-search").addEventListener("input", (e) => renderFin(e.target.value));

  // Industries & Pitches
  document.getElementById("ind-cards").innerHTML = industries
    .map(
      (i) => `
    <div class="card">
      <div class="card-top">
        <strong>${i.industry}</strong>
        <span class="pill ${i.status === "MISSED GAP" ? "gap" : "ok"}">${i.status} (${i.episodes_count})</span>
      </div>
      <div class="detail">${i.examples}</div>
    </div>`
    )
    .join("");

  document.getElementById("pitch-cards").innerHTML = pitches
    .map(
      (p) => `
    <div class="card">
      <div class="card-top">
        <strong>${p.topic}</strong>
        <span class="pill gap">${p.missed_industry}</span>
      </div>
      <div class="detail"><strong>Suggested Guests:</strong> ${p.suggested_guests}</div>
      <div class="detail">${p.why_it_hits}</div>
    </div>`
    )
    .join("");
}

loadAll();
