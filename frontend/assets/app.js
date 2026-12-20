(function () {
  "use strict";

  let universe = null;
  let activeBook = "quality";

  function renderAll() {
    if (!universe) return;
    const b = universe.books[activeBook];
    const sMkt = parseFloat(document.getElementById("s-mkt").value);
    const sMom = parseFloat(document.getElementById("s-mom").value);
    const sDur = parseFloat(document.getElementById("s-dur").value);

    document.getElementById("s-mkt-v").textContent = `${sMkt >= 0 ? "+" : ""}${sMkt}%`;
    document.getElementById("s-mom-v").textContent = `${sMom >= 0 ? "+" : ""}${sMom}%`;
    document.getElementById("s-dur-v").textContent = `${sDur >= 0 ? "+" : ""}${sDur} bps`;

    const bMkt = b.factors.find((x) => x.id === "MKT").beta;
    const bMom = b.factors.find((x) => x.id === "MOM").beta;
    const bDur = b.factors.find((x) => x.id === "DUR").beta;
    const stressBps = Math.round(bMkt * sMkt * 100 + bMom * sMom * 100 + bDur * sDur);

    document.getElementById("k-tot").textContent = `${b.total_return_pct >= 0 ? "+" : ""}${b.total_return_pct.toFixed(2)}%`;
    document.getElementById("k-alpha").textContent = `Alpha ${b.alpha_bps >= 0 ? "+" : ""}${b.alpha_bps.toFixed(0)} bps`;
    document.getElementById("k-ir").textContent = b.info_ratio.toFixed(2);
    document.getElementById("k-te").textContent = `Tracking Error ${b.tracking_error_pct.toFixed(1)}%`;
    document.getElementById("k-idio").textContent = `${b.idio_risk_pct.toFixed(1)}%`;

    const stEl = document.getElementById("k-stress");
    stEl.textContent = `${stressBps >= 0 ? "+" : ""}${stressBps} bps`;
    stEl.style.color = stressBps < 0 ? "var(--red)" : stressBps > 0 ? "var(--green)" : "var(--ink)";

    const cb = document.getElementById("crowd-badge");
    cb.textContent = `Crowding Z-Score: ${b.crowding_label}`;
    cb.className = `tag ${b.crowding_cls} mono`;

    document.getElementById("add-badge").textContent = `Additivity: ${b.additivity_err_bps.toFixed(2)} bps err`;

    document.getElementById("lbl-fac-risk").textContent = `Factor Risk: ${b.factor_risk_pct.toFixed(1)}%`;
    document.getElementById("lbl-idio-risk").textContent = `Idiosyncratic: ${b.idio_risk_pct.toFixed(1)}%`;
    document.getElementById("bar-fac").style.width = `${b.factor_risk_pct}%`;
    document.getElementById("bar-idio").style.width = `${b.idio_risk_pct}%`;

    const maxAbs = Math.max(...b.factors.map((f) => Math.abs(f.contrib_bps)), 200);
    document.getElementById("attr-bars").innerHTML = b.factors
      .map((f) => {
        const fill = f.is_alpha ? "#1D4ED8" : f.contrib_bps >= 0 ? "#15803D" : "#B91C1C";
        const w = Math.max(4, (Math.abs(f.contrib_bps) / maxAbs) * 100);
        return `
          <div class="attr-row">
            <div class="attr-top">
              <span><strong>${f.name}</strong> ${f.beta !== null ? `<span class="mono" style="color:#64748B;">(&beta; ${f.beta >= 0 ? "+" : ""}${f.beta.toFixed(2)})</span>` : ""}</span>
              <span class="mono" style="font-weight:700;color:${fill};">${f.contrib_bps >= 0 ? "+" : ""}${f.contrib_bps.toFixed(0)} bps</span>
            </div>
            <div class="attr-track"><div class="attr-fill" style="width:${w.toFixed(1)}%;background:${fill};"></div></div>
          </div>
        `;
      })
      .join("");

    document.getElementById("holdings-tbody").innerHTML = b.holdings
      .map(
        (h) => `
        <tr>
          <td><strong class="mono">${h.ticker}</strong> ${h.name}</td>
          <td class="mono">${h.sector}</td>
          <td class="num mono ${h.weight_pct < 0 ? "red" : ""}">${h.weight_pct >= 0 ? "+" : ""}${h.weight_pct.toFixed(1)}%</td>
          <td class="num mono">${h.mkt_beta.toFixed(2)}</td>
          <td class="num mono">${h.qmj_beta.toFixed(2)}</td>
          <td class="num mono">${h.mom_beta.toFixed(2)}</td>
          <td class="num mono">${h.dur_beta.toFixed(2)}</td>
          <td class="num mono ${h.idio_alpha_bps >= 0 ? "green" : "red"}">${h.idio_alpha_bps >= 0 ? "+" : ""}${h.idio_alpha_bps.toFixed(0)} bps</td>
          <td class="num mono ${h.contrib_bps >= 0 ? "green" : "red"}">${h.contrib_bps >= 0 ? "+" : ""}${h.contrib_bps.toFixed(0)} bps</td>
        </tr>
      `
      )
      .join("");

    if (universe.evals) {
      document.getElementById("evals-tbody").innerHTML = universe.evals.results
        .map(
          (r) => `
          <tr>
            <td class="mono">${r.id}</td>
            <td class="mono">${r.check}</td>
            <td><span class="tag ${r.passed ? "tag-green" : "tag-red"} mono">${r.passed ? "PASS" : "FAIL"}</span></td>
            <td class="mono">${r.detail}</td>
          </tr>
        `
        )
        .join("");
    }
  }

  function wireControls() {
    document.querySelectorAll(".mode-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeBook = btn.dataset.book;
        document.querySelectorAll(".mode-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderAll();
      });
    });

    document.querySelectorAll(".wb-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".wb-tab").forEach((t) => t.classList.remove("active"));
        document.querySelectorAll(".wb-panel").forEach((p) => p.classList.remove("active"));
        tab.classList.add("active");
        document.getElementById(`wb-${tab.dataset.wb}`).classList.add("active");
      });
    });

    ["s-mkt", "s-mom", "s-dur"].forEach((id) => document.getElementById(id).addEventListener("input", renderAll));

    document.getElementById("reset-shocks").addEventListener("click", () => {
      document.getElementById("s-mkt").value = "0";
      document.getElementById("s-mom").value = "0";
      document.getElementById("s-dur").value = "0";
      renderAll();
    });
  }

  async function init() {
    wireControls();
    try {
      const resp = await fetch("data/universe.json");
      if (!resp.ok) throw new Error("Missing snapshot");
      universe = await resp.json();
    } catch (_e) {
      const resp = await fetch("/api/universe");
      universe = await resp.json();
    }
    renderAll();
  }

  init();
})();
