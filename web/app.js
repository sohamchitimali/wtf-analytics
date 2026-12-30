async function loadAll() {
  const [episodes, mc, financials, industries, pitches, degrees] = await Promise.all([
    fetch("data/episodes.json").then((r) => r.json()),
    fetch("data/middle_class_verified.json").then((r) => r.json()),
    fetch("data/financial_claims.json").then((r) => r.json()),
    fetch("data/industry_coverage.json").then((r) => r.json()),
    fetch("data/future_pitches.json").then((r) => r.json()),
    fetch("data/founder_degrees.json").then((r) => r.json()),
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
    { val: financials.length, lbl: "Financial & Valuation Claims" },
    { val: `${degrees.length} Founders`, lbl: "Valuation vs. Degrees Graph ↓", href: "#degrees" },
  ];
  document.getElementById("kpis").innerHTML = kpis
    .map((k) =>
      k.href
        ? `<a class="kpi kpi-link" href="${k.href}"><div class="val">${k.val}</div><div class="lbl">${k.lbl}</div></a>`
        : `<div class="kpi"><div class="val">${k.val}</div><div class="lbl">${k.lbl}</div></div>`
    )
    .join("");

  // Expandable Answer Spotlight Founders List
  document.getElementById("answer-founders-list").innerHTML = mc
    .map(
      (m) => `
    <div class="mini-founder">
      <strong>${m.speaker}</strong>
      <div class="detail">${m.role_company}</div>
      <div class="quote" style="font-size:12px;">"${m.exact_quote}"</div>
      <a href="${m.youtube_url}" target="_blank" rel="noopener">${m.timestamp} ↗</a>
    </div>`
    )
    .join("");

  const answerToggle = document.getElementById("answer-toggle");
  const answerPanel = document.getElementById("answer-founders-panel");
  const answerCta = document.getElementById("answer-cta-label");
  answerToggle.addEventListener("click", () => {
    const open = answerToggle.getAttribute("aria-expanded") === "true";
    answerToggle.setAttribute("aria-expanded", String(!open));
    answerPanel.hidden = open;
    answerCta.textContent = open ? "Click to see all 15 founders ▾" : "Hide founders ▴";
  });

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

  // Valuation vs. Degree Tier Chart
  const tierNames = ["Dropout / No Degree", "Tier 2 / Regional", "Tier 1 (IIT / IIM / Ivy)"];
  const tierStats = [0, 1, 2].map((t) => {
    const items = degrees.filter((d) => d.tier_num === t);
    const mcCount = items.filter((d) => d.middle_class).length;
    const vals = items.map((d) => d.valuation_b).sort((a, b) => a - b);
    const med = vals[Math.floor(vals.length / 2)] || 0;
    return { name: tierNames[t], count: items.length, mcPct: Math.round((mcCount / items.length) * 100), med };
  });
  document.getElementById("degree-kpis").innerHTML = tierStats
    .map(
      (s) => `
    <div class="kpi">
      <div class="val">$${s.med >= 1000 ? (s.med / 1000).toFixed(1) + "T" : s.med + "B"}</div>
      <div class="lbl">${s.name} • Median (${s.count} founders, ${s.mcPct}% MC)</div>
    </div>`
    )
    .join("");

  const selectFounder = (d) => {
    document.getElementById("degree-detail").innerHTML = `
      <div class="card-top">
        <span class="pill ${d.middle_class ? "ok" : ""}">${d.middle_class ? "CLAIMED MIDDLE CLASS" : "NO MC CLAIM"}</span>
        <span class="pill">${d.valuation_label}</span>
      </div>
      <strong style="font-size:18px;">${d.founder}</strong>
      <div class="detail"><strong>Company:</strong> ${d.company}</div>
      <div class="detail"><strong>Degree Tier:</strong> ${d.tier}</div>
      <div class="detail"><strong>Education:</strong> ${d.education}</div>
      <div class="detail"><a href="${d.url}" target="_blank" rel="noopener">${d.episode} ↗</a></div>
    `;
  };

  const renderDegreeChart = (filter = "all") => {
    const list = degrees.filter((d) => {
      if (filter === "all") return true;
      if (filter === "mc") return d.middle_class;
      return String(d.tier_num) === filter;
    });

    const W = 740, H = 420;
    const padL = 68, padR = 30, padT = 26, padB = 56;
    const plotW = W - padL - padR;
    const plotH = H - padT - padB;
    const minLog = Math.log10(0.8);
    const maxLog = Math.log10(4000);
    const yFor = (v) => padT + plotH - ((Math.log10(v) - minLog) / (maxLog - minLog)) * plotH;
    const colW = plotW / 3;

    const yTicks = [
      { v: 1, l: "$1B" },
      { v: 5, l: "$5B" },
      { v: 15, l: "$15B" },
      { v: 50, l: "$50B" },
      { v: 150, l: "$150B" },
      { v: 1000, l: "$1T+" },
    ];

    const gridLines = yTicks
      .map((t) => {
        const y = yFor(t.v);
        return `
          <line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="rgba(11,14,12,0.12)" stroke-dasharray="4 4"/>
          <text x="${padL - 10}" y="${y + 4}" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="11" fill="#3F4A43">${t.l}</text>
        `;
      })
      .join("");

    const colHeaders = tierNames
      .map((name, i) => {
        const cx = padL + colW * (i + 0.5);
        return `
          <line x1="${padL + colW * i}" y1="${padT}" x2="${padL + colW * i}" y2="${H - padB}" stroke="rgba(11,14,12,0.14)"/>
          <text x="${cx}" y="${H - 22}" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="13" font-weight="700" fill="#0B0E0C">${name}</text>
        `;
      })
      .join("");

    // Deterministic spread inside each tier column
    const tierIdxCount = { 0: 0, 1: 0, 2: 0 };
    const bubbles = list
      .map((d, idx) => {
        const n = tierIdxCount[d.tier_num]++;
        const offsets = [0, -46, 46, -24, 24, -66, 66, -12, 12, -55, 55, -35, 35];
        const cx = padL + colW * (d.tier_num + 0.5) + offsets[n % offsets.length];
        const cy = yFor(d.valuation_b);
        const r = Math.max(9, Math.min(22, 8 + Math.log10(d.valuation_b + 1) * 4));
        const fill = d.middle_class ? "#1AA167" : "#E9B639";
        const shortName = d.company.split(" ")[0];
        return `
          <g class="chart-bubble" data-idx="${idx}" tabindex="0" role="button" aria-label="${d.founder} (${d.company}) ${d.valuation_label}">
            <circle cx="${cx + 2}" cy="${cy + 2}" r="${r}" fill="#0B0E0C"/>
            <circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke="#0B0E0C" stroke-width="1.8"/>
            <text x="${cx}" y="${cy - r - 5}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" font-weight="700" fill="#0B0E0C">${shortName}</text>
          </g>
        `;
      })
      .join("");

    document.getElementById("degree-chart").innerHTML = `
      <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Company Valuation vs Founder Degree Tier">
        ${gridLines}
        ${colHeaders}
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${H - padB}" stroke="#0B0E0C" stroke-width="1.5"/>
        <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#0B0E0C" stroke-width="1.5"/>
        ${bubbles}
      </svg>
    `;

    document.querySelectorAll(".chart-bubble").forEach((el) => {
      const item = list[Number(el.dataset.idx)];
      el.addEventListener("mouseenter", () => selectFounder(item));
      el.addEventListener("click", () => selectFounder(item));
      el.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          selectFounder(item);
        }
      });
    });

    if (list.length > 0) selectFounder(list[0]);
  };

  renderDegreeChart("all");
  document.querySelectorAll("#degree-filters .filter-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#degree-filters .filter-pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderDegreeChart(btn.dataset.filter);
    });
  });

  // Google Pay / UPI Dialog
  const upiDialog = document.getElementById("upi-dialog");
  document.getElementById("open-upi").addEventListener("click", () => upiDialog.showModal());
  document.getElementById("close-upi").addEventListener("click", () => upiDialog.close());
  upiDialog.addEventListener("click", (e) => {
    if (e.target === upiDialog) upiDialog.close();
  });
  document.getElementById("copy-upi").addEventListener("click", async (e) => {
    await navigator.clipboard.writeText("sohamchitimali@okaxis");
    e.target.textContent = "Copied!";
    setTimeout(() => (e.target.textContent = "Copy UPI ID"), 1800);
  });
}

loadAll();
