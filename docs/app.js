(() => {
  "use strict";

  const STORAGE_KEY = "freelance_earnings_tracker_v1";
  const GIG_STATUSES = ["Active", "Completed", "Cancelled"];
  const PAYMENT_METHODS = ["Bank Transfer", "Credit Card", "PayPal", "UPI", "Check", "Cash", "Other"];

  function defaultData() {
    return {
      nextIds: { clients: 6, gigs: 9, invoices: 11, payments: 8 },
      clients: [
        { client_id: 1, name: "Aarav Mehta", company: "Vertex Labs", email: "aarav@vertexlabs.io", phone: "+91-98200-11223", address: "Bengaluru, IN", created_date: "2026-07-05" },
        { client_id: 2, name: "Elena Rostova", company: "Northstar Media", email: "elena@northstarmedia.co", phone: "+1-415-555-0192", address: "San Francisco, US", created_date: "2026-07-18" },
        { client_id: 3, name: "Liam O'Connor", company: "Harbor Analytics", email: "liam@harboranalytics.uk", phone: "+44-20-7946-0821", address: "London, UK", created_date: "2026-08-10" },
        { client_id: 4, name: "Sofia Alvarez", company: "Verde Commerce", email: "sofia@verdecommerce.com", phone: "+1-512-555-0148", address: "Austin, US", created_date: "2026-09-02" },
        { client_id: 5, name: "Noah Takahashi", company: "Kuro Studio", email: "noah@kurostudio.jp", phone: "+81-3-5555-0174", address: "Tokyo, JP", created_date: "2026-10-12" }
      ],
      gigs: [
        { gig_id: 1, client_id: 1, title: "SaaS Dashboard Redesign", category: "UI/UX Design", description: "Design system and analytics views in Figma", agreed_rate: 2400, status: "Completed", start_date: "2026-07-10", end_date: "2026-08-05" },
        { gig_id: 2, client_id: 2, title: "Editorial CMS Migration", category: "Web Development", description: "Migrate legacy blog to headless CMS + Next.js", agreed_rate: 3600, status: "Completed", start_date: "2026-07-22", end_date: "2026-09-10" },
        { gig_id: 3, client_id: 3, title: "Executive KPI SQL Pipeline", category: "Data Engineering", description: "Build SQLite/Postgres reporting pipeline", agreed_rate: 1850, status: "Completed", start_date: "2026-08-15", end_date: "2026-09-05" },
        { gig_id: 4, client_id: 4, title: "Checkout Conversion Audit", category: "Consulting", description: "Funnel analysis, copy edits, and UX fixes", agreed_rate: 1200, status: "Completed", start_date: "2026-09-08", end_date: "2026-09-25" },
        { gig_id: 5, client_id: 1, title: "Mobile App Design Polish", category: "UI/UX Design", description: "iOS/Android screen refinement and prototypes", agreed_rate: 1600, status: "Completed", start_date: "2026-10-01", end_date: "2026-10-28" },
        { gig_id: 6, client_id: 5, title: "Portfolio Site Build", category: "Web Development", description: "Interactive showcase site with animation", agreed_rate: 2800, status: "Active", start_date: "2026-10-20", end_date: "" },
        { gig_id: 7, client_id: 2, title: "Monthly Performance Retainer", category: "Consulting", description: "Core Web Vitals and SEO monitoring retainer", agreed_rate: 950, status: "Active", start_date: "2026-11-01", end_date: "" },
        { gig_id: 8, client_id: 3, title: "Automated Billing Export", category: "Backend Dev", description: "CSV and PDF invoice export microservice", agreed_rate: 2100, status: "Active", start_date: "2026-11-18", end_date: "" }
      ],
      invoices: [
        { invoice_id: 1, gig_id: 1, invoice_number: "INV-2026-001", issue_date: "2026-08-06", due_date: "2026-08-20", amount: 2400, notes: "Full project fee for SaaS dashboard" },
        { invoice_id: 2, gig_id: 2, invoice_number: "INV-2026-002", issue_date: "2026-08-15", due_date: "2026-08-30", amount: 1800, notes: "50% milestone deposit" },
        { invoice_id: 3, gig_id: 2, invoice_number: "INV-2026-003", issue_date: "2026-09-12", due_date: "2026-09-27", amount: 1800, notes: "Final 50% milestone upon launch" },
        { invoice_id: 4, gig_id: 3, invoice_number: "INV-2026-004", issue_date: "2026-09-06", due_date: "2026-09-21", amount: 1850, notes: "KPI pipeline delivery" },
        { invoice_id: 5, gig_id: 4, invoice_number: "INV-2026-005", issue_date: "2026-09-28", due_date: "2026-10-12", amount: 1200, notes: "Conversion audit deliverable" },
        { invoice_id: 6, gig_id: 5, invoice_number: "INV-2026-006", issue_date: "2026-10-30", due_date: "2026-11-15", amount: 1600, notes: "Mobile design handoff" },
        { invoice_id: 7, gig_id: 6, invoice_number: "INV-2026-007", issue_date: "2026-11-02", due_date: "2026-11-20", amount: 1400, notes: "Deposit invoice (half received, balance overdue)" },
        { invoice_id: 8, gig_id: 7, invoice_number: "INV-2026-008", issue_date: "2026-11-15", due_date: "2026-11-30", amount: 950, notes: "November retainer invoice" },
        { invoice_id: 9, gig_id: 8, invoice_number: "INV-2026-009", issue_date: "2026-12-05", due_date: "2026-12-28", amount: 1050, notes: "Milestone 1 billing export API" },
        { invoice_id: 10, gig_id: 6, invoice_number: "INV-2026-010", issue_date: "2026-12-10", due_date: "2027-01-05", amount: 1400, notes: "Milestone 2 final site launch" }
      ],
      payments: [
        { payment_id: 1, invoice_id: 1, payment_date: "2026-08-18", amount_paid: 2400, payment_method: "UPI", reference_code: "UPI-884120", notes: "Settled ahead of due date" },
        { payment_id: 2, invoice_id: 2, payment_date: "2026-08-28", amount_paid: 1800, payment_method: "Bank Transfer", reference_code: "WIRE-2026-44", notes: "Deposit received" },
        { payment_id: 3, invoice_id: 3, payment_date: "2026-09-25", amount_paid: 1800, payment_method: "Bank Transfer", reference_code: "WIRE-2026-61", notes: "Final payment received" },
        { payment_id: 4, invoice_id: 4, payment_date: "2026-09-20", amount_paid: 1850, payment_method: "PayPal", reference_code: "PP-90123A", notes: "Paid via PayPal invoice" },
        { payment_id: 5, invoice_id: 5, payment_date: "2026-10-10", amount_paid: 1200, payment_method: "Credit Card", reference_code: "STR-44219", notes: "Card settlement" },
        { payment_id: 6, invoice_id: 6, payment_date: "2026-11-12", amount_paid: 1600, payment_method: "UPI", reference_code: "UPI-923411", notes: "Full mobile polish payment" },
        { payment_id: 7, invoice_id: 7, payment_date: "2026-11-18", amount_paid: 700, payment_method: "Bank Transfer", reference_code: "WIRE-2026-88", notes: "Partial 50% transfer" }
      ]
    };
  }

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (_) { /* ignore */ }
    return defaultData();
  }

  function saveState() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  }

  let state = loadState();
  let currentView = "dashboard";
  let onModalSubmit = null;

  const todayISO = () => new Date().toISOString().slice(0, 10);
  const fmtMoney = (n) => "$" + Number(n || 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");

  function daysBetween(fromISO, toISO) {
    const a = new Date(fromISO + "T00:00:00Z");
    const b = new Date(toISO + "T00:00:00Z");
    return Math.round((b - a) / 86400000);
  }

  function statusBadge(status) {
    const key = String(status).toLowerCase().split(" ")[0];
    return `<span class="badge badge-${esc(key)}">${esc(status)}</span>`;
  }

  function toast(msg, isError = false) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.className = "toast show" + (isError ? " error" : "");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => { el.className = "toast"; }, 3000);
  }

  // Derived relational helpers
  function getClient(id) {
    return state.clients.find((c) => c.client_id === Number(id));
  }

  function getGig(id) {
    return state.gigs.find((g) => g.gig_id === Number(id));
  }

  function getInvoicePaid(invoiceId) {
    return state.payments
      .filter((p) => p.invoice_id === Number(invoiceId))
      .reduce((sum, p) => sum + Number(p.amount_paid), 0);
  }

  function enrichInvoice(inv) {
    const gig = getGig(inv.gig_id);
    const client = gig ? getClient(gig.client_id) : null;
    const paid = getInvoicePaid(inv.invoice_id);
    const balance = Math.max(0, Number((inv.amount - paid).toFixed(2)));
    const today = todayISO();
    let status = "Pending";
    let daysOverdue = 0;
    if (paid >= inv.amount - 0.005) {
      status = "Paid";
    } else if (inv.due_date < today) {
      status = "Overdue";
      daysOverdue = daysBetween(inv.due_date, today);
    } else if (paid > 0.005) {
      status = "Partially Paid";
    }
    return {
      ...inv,
      gig_title: gig ? gig.title : "(Unknown)",
      client_name: client ? client.name : "(Unknown)",
      total_paid: paid,
      balance_due: balance,
      status,
      days_overdue: daysOverdue
    };
  }

  function nextInvoiceNumber() {
    const year = new Date().getFullYear();
    const prefix = `INV-${year}-`;
    let max = 0;
    state.invoices.forEach((inv) => {
      if (inv.invoice_number.startsWith(prefix)) {
        const num = parseInt(inv.invoice_number.slice(prefix.length), 10);
        if (!Number.isNaN(num) && num > max) max = num;
      }
    });
    return `${prefix}${String(max + 1).padStart(3, "0")}`;
  }

  function getMonthlyRows(year = "") {
    const map = new Map();
    state.payments.forEach((p) => {
      const m = p.payment_date.slice(0, 7);
      if (year && !m.startsWith(year)) return;
      if (!map.has(m)) map.set(m, { month: m, count: 0, total: 0 });
      const row = map.get(m);
      row.count += 1;
      row.total += Number(p.amount_paid);
    });
    return Array.from(map.values())
      .sort((a, b) => a.month.localeCompare(b.month))
      .map((r) => ({ ...r, avg: r.count ? r.total / r.count : 0 }));
  }

  // Rendering
  function updateBadges() {
    const enriched = state.invoices.map(enrichInvoice);
    const overdueCount = enriched.filter((i) => i.status === "Overdue").length;
    document.getElementById("badgeGigs").textContent = state.gigs.length;
    document.getElementById("badgeClients").textContent = state.clients.length;
    document.getElementById("badgePayments").textContent = state.payments.length;
    const overdueEl = document.getElementById("badgeOverdue");
    overdueEl.textContent = overdueCount;
    overdueEl.className = overdueCount > 0 ? "nav-badge danger" : "nav-badge";
  }

  function renderDashboard() {
    const enriched = state.invoices.map(enrichInvoice);
    const totalInvoiced = enriched.reduce((s, i) => s + Number(i.amount), 0);
    const totalEarned = state.payments.reduce((s, p) => s + Number(p.amount_paid), 0);
    const totalOverdue = enriched.filter((i) => i.status === "Overdue").reduce((s, i) => s + i.balance_due, 0);
    const totalPending = enriched.filter((i) => i.status !== "Overdue" && i.status !== "Paid").reduce((s, i) => s + i.balance_due, 0);
    const avgInvoice = enriched.length ? totalInvoiced / enriched.length : 0;
    const avgPayment = state.payments.length ? totalEarned / state.payments.length : 0;
    const activeGigs = state.gigs.filter((g) => g.status === "Active").length;

    document.getElementById("kpiGrid").innerHTML = `
      <div class="kpi-card">
        <div class="kpi-label">Total Earned</div>
        <div class="kpi-value success">${fmtMoney(totalEarned)}</div>
        <div class="kpi-sub">${state.payments.length} payments · Avg ${fmtMoney(avgPayment)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Total Invoiced</div>
        <div class="kpi-value primary">${fmtMoney(totalInvoiced)}</div>
        <div class="kpi-sub">${enriched.length} invoices · Avg ${fmtMoney(avgInvoice)}</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Pending (Not Due)</div>
        <div class="kpi-value">${fmtMoney(totalPending)}</div>
        <div class="kpi-sub">${enriched.filter((i) => i.status === "Pending" || i.status === "Partially Paid").length} open invoices</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">Overdue Balance</div>
        <div class="kpi-value danger">${fmtMoney(totalOverdue)}</div>
        <div class="kpi-sub">${enriched.filter((i) => i.status === "Overdue").length} overdue · ${activeGigs} active gigs</div>
      </div>
    `;

    // Populate year filter options
    const years = Array.from(new Set(state.payments.map((p) => p.payment_date.slice(0, 4)))).sort();
    const yearSelect = document.getElementById("reportYearFilter");
    const prevYear = yearSelect.value;
    yearSelect.innerHTML = `<option value="">All Years</option>` + years.map((y) => `<option value="${y}">${y}</option>`).join("");
    if (years.includes(prevYear)) yearSelect.value = prevYear;

    const monthly = getMonthlyRows(yearSelect.value);
    renderMonthlyChart(monthly);

    document.getElementById("monthlyReportTable").innerHTML = monthly.length
      ? `<table><thead><tr><th>Month</th><th class="num">Payments</th><th class="num">Total Earned</th><th class="num">Avg Payment</th></tr></thead><tbody>
          ${monthly.map((r) => `<tr><td><strong>${esc(r.month)}</strong></td><td class="num">${r.count}</td><td class="num">${fmtMoney(r.total)}</td><td class="num">${fmtMoney(r.avg)}</td></tr>`).join("")}
         </tbody></table>`
      : `<div class="empty-state">No payment data for the selected period.</div>`;

    const pendingRows = enriched.filter((i) => i.balance_due > 0.005).sort((a, b) => a.due_date.localeCompare(b.due_date));
    document.getElementById("overdueTotalBadge").textContent = `${fmtMoney(totalOverdue)} overdue`;
    document.getElementById("pendingReportTable").innerHTML = pendingRows.length
      ? `<table><thead><tr><th>Invoice</th><th>Client</th><th>Due</th><th class="num">Balance</th><th>Status</th></tr></thead><tbody>
          ${pendingRows.map((i) => `<tr>
            <td><strong>${esc(i.invoice_number)}</strong></td>
            <td>${esc(i.client_name)}</td>
            <td>${esc(i.due_date)}${i.days_overdue > 0 ? `<br><small style="color:var(--danger)">${i.days_overdue}d late</small>` : ""}</td>
            <td class="num">${fmtMoney(i.balance_due)}</td>
            <td>${statusBadge(i.status)}</td>
          </tr>`).join("")}
         </tbody></table>`
      : `<div class="empty-state">All invoices are settled!</div>`;

    // Earnings by Client
    const byClient = state.clients.map((c) => {
      const cGigs = state.gigs.filter((g) => g.client_id === c.client_id);
      const gigIds = new Set(cGigs.map((g) => g.gig_id));
      const cInvs = enriched.filter((i) => gigIds.has(i.gig_id));
      const invoiced = cInvs.reduce((s, i) => s + Number(i.amount), 0);
      const paid = cInvs.reduce((s, i) => s + i.total_paid, 0);
      return { name: c.name, company: c.company || "-", gigs: cGigs.length, invoiced, paid, outstanding: invoiced - paid };
    }).sort((a, b) => b.paid - a.paid);

    document.getElementById("clientReportTable").innerHTML = `<table><thead><tr><th>Client</th><th class="num">Gigs</th><th class="num">Invoiced</th><th class="num">Paid</th><th class="num">Due</th></tr></thead><tbody>
      ${byClient.map((r) => `<tr><td><strong>${esc(r.name)}</strong><br><small style="color:var(--text-muted)">${esc(r.company)}</small></td><td class="num">${r.gigs}</td><td class="num">${fmtMoney(r.invoiced)}</td><td class="num">${fmtMoney(r.paid)}</td><td class="num">${fmtMoney(r.outstanding)}</td></tr>`).join("")}
    </tbody></table>`;

    // Earnings by Category
    const catMap = new Map();
    state.gigs.forEach((g) => {
      if (!catMap.has(g.category)) catMap.set(g.category, { category: g.category, count: 0, rateSum: 0, collected: 0 });
      const row = catMap.get(g.category);
      row.count += 1;
      row.rateSum += Number(g.agreed_rate);
      const gInvIds = new Set(state.invoices.filter((i) => i.gig_id === g.gig_id).map((i) => i.invoice_id));
      row.collected += state.payments.filter((p) => gInvIds.has(p.invoice_id)).reduce((s, p) => s + Number(p.amount_paid), 0);
    });
    const byCat = Array.from(catMap.values()).sort((a, b) => b.collected - a.collected);
    document.getElementById("categoryReportTable").innerHTML = `<table><thead><tr><th>Category</th><th class="num">Gigs</th><th class="num">Avg Rate</th><th class="num">Collected</th></tr></thead><tbody>
      ${byCat.map((r) => `<tr><td><strong>${esc(r.category)}</strong></td><td class="num">${r.count}</td><td class="num">${fmtMoney(r.rateSum / r.count)}</td><td class="num">${fmtMoney(r.collected)}</td></tr>`).join("")}
    </tbody></table>`;
  }

  function renderMonthlyChart(rows) {
    const el = document.getElementById("monthlyChart");
    if (!rows.length) {
      el.innerHTML = `<div class="empty-state">Record payments to see your monthly earnings chart.</div>`;
      return;
    }
    const width = Math.max(560, rows.length * 110);
    const height = 240;
    const pad = { top: 28, right: 24, bottom: 40, left: 68 };
    const plotW = width - pad.left - pad.right;
    const plotH = height - pad.top - pad.bottom;
    const maxVal = Math.max(...rows.map((r) => r.total), 100);
    const yMax = Math.ceil(maxVal / 500) * 500;
    const step = plotW / rows.length;
    const barW = Math.min(56, step * 0.58);

    const gridLines = [0, 0.25, 0.5, 0.75, 1].map((t) => {
      const y = pad.top + plotH * (1 - t);
      const val = yMax * t;
      return `<line x1="${pad.left}" y1="${y}" x2="${width - pad.right}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="${t === 0 ? "" : "4 4"}" />
              <text x="${pad.left - 10}" y="${y + 4}" text-anchor="end" fill="#64748b" font-size="11">$${val.toLocaleString("en-US")}</text>`;
    }).join("");

    const bars = rows.map((r, i) => {
      const bh = (r.total / yMax) * plotH;
      const x = pad.left + i * step + (step - barW) / 2;
      const y = pad.top + plotH - bh;
      return `<g>
        <rect class="bar-rect" x="${x}" y="${y}" width="${barW}" height="${bh}" rx="6" fill="url(#barGrad)">
          <title>${r.month}: ${fmtMoney(r.total)} (${r.count} payment${r.count === 1 ? "" : "s"})</title>
        </rect>
        <text x="${x + barW / 2}" y="${y - 8}" text-anchor="middle" fill="#0f172a" font-size="11" font-weight="700">$${Math.round(r.total).toLocaleString("en-US")}</text>
        <text x="${x + barW / 2}" y="${height - 16}" text-anchor="middle" fill="#64748b" font-size="12" font-weight="600">${esc(r.month)}</text>
      </g>`;
    }).join("");

    el.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="100%" style="max-height:260px;">
      <defs>
        <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#2563eb" />
          <stop offset="100%" stop-color="#3b82f6" />
        </linearGradient>
      </defs>
      ${gridLines}
      ${bars}
    </svg>`;
  }

  function renderGigs() {
    const filter = document.getElementById("gigStatusFilter").value;
    const rows = state.gigs
      .filter((g) => !filter || g.status === filter)
      .sort((a, b) => b.start_date.localeCompare(a.start_date));

    document.getElementById("gigsTable").innerHTML = rows.length
      ? `<table><thead><tr><th>ID</th><th>Title</th><th>Client</th><th>Category</th><th class="num">Agreed Rate</th><th>Status</th><th>Dates</th><th>Actions</th></tr></thead><tbody>
          ${rows.map((g) => {
            const c = getClient(g.client_id);
            return `<tr>
              <td>#${g.gig_id}</td>
              <td><strong>${esc(g.title)}</strong>${g.description ? `<br><small style="color:var(--text-muted)">${esc(g.description)}</small>` : ""}</td>
              <td>${esc(c ? c.name : "-")}</td>
              <td>${esc(g.category)}</td>
              <td class="num">${fmtMoney(g.agreed_rate)}</td>
              <td>${statusBadge(g.status)}</td>
              <td>${esc(g.start_date)} → ${esc(g.end_date || "Ongoing")}</td>
              <td class="actions-cell">
                <button class="btn btn-secondary btn-sm" data-edit-gig="${g.gig_id}">Edit</button>
                <button class="btn btn-danger btn-sm" data-delete-gig="${g.gig_id}">Delete</button>
              </td>
            </tr>`;
          }).join("")}
         </tbody></table>`
      : `<div class="empty-state">No gigs match this filter.</div>`;
  }

  function renderClients() {
    document.getElementById("clientsTable").innerHTML = state.clients.length
      ? `<table><thead><tr><th>ID</th><th>Name</th><th>Company</th><th>Email</th><th>Phone</th><th class="num">Gigs</th><th>Since</th><th>Actions</th></tr></thead><tbody>
          ${state.clients.map((c) => {
            const count = state.gigs.filter((g) => g.client_id === c.client_id).length;
            return `<tr>
              <td>#${c.client_id}</td>
              <td><strong>${esc(c.name)}</strong>${c.address ? `<br><small style="color:var(--text-muted)">${esc(c.address)}</small>` : ""}</td>
              <td>${esc(c.company || "-")}</td>
              <td>${esc(c.email)}</td>
              <td>${esc(c.phone || "-")}</td>
              <td class="num">${count}</td>
              <td>${esc(c.created_date)}</td>
              <td class="actions-cell">
                <button class="btn btn-secondary btn-sm" data-edit-client="${c.client_id}">Edit</button>
                <button class="btn btn-danger btn-sm" data-delete-client="${c.client_id}">Delete</button>
              </td>
            </tr>`;
          }).join("")}
         </tbody></table>`
      : `<div class="empty-state">No clients yet. Click "Add Client" to get started.</div>`;
  }

  function renderInvoices() {
    const filter = document.getElementById("invoiceStatusFilter").value;
    const rows = state.invoices
      .map(enrichInvoice)
      .filter((i) => !filter || i.status === filter)
      .sort((a, b) => b.due_date.localeCompare(a.due_date));

    document.getElementById("invoicesTable").innerHTML = rows.length
      ? `<table><thead><tr><th>Invoice #</th><th>Client / Gig</th><th>Issue</th><th>Due</th><th class="num">Amount</th><th class="num">Paid</th><th class="num">Balance</th><th>Status</th><th>Actions</th></tr></thead><tbody>
          ${rows.map((i) => `<tr>
            <td><strong>${esc(i.invoice_number)}</strong></td>
            <td>${esc(i.client_name)}<br><small style="color:var(--text-muted)">${esc(i.gig_title)}</small></td>
            <td>${esc(i.issue_date)}</td>
            <td>${esc(i.due_date)}${i.days_overdue > 0 ? `<br><small style="color:var(--danger)">${i.days_overdue}d late</small>` : ""}</td>
            <td class="num">${fmtMoney(i.amount)}</td>
            <td class="num">${fmtMoney(i.total_paid)}</td>
            <td class="num">${fmtMoney(i.balance_due)}</td>
            <td>${statusBadge(i.status)}</td>
            <td class="actions-cell">
              ${i.balance_due > 0.005 ? `<button class="btn btn-success btn-sm" data-pay-invoice="${i.invoice_id}">Pay</button>` : ""}
              <button class="btn btn-secondary btn-sm" data-edit-invoice="${i.invoice_id}">Edit</button>
              <button class="btn btn-danger btn-sm" data-delete-invoice="${i.invoice_id}">Delete</button>
            </td>
          </tr>`).join("")}
         </tbody></table>`
      : `<div class="empty-state">No invoices match this filter.</div>`;
  }

  function renderPayments() {
    const method = document.getElementById("paymentMethodFilter").value;
    const rows = state.payments
      .filter((p) => !method || p.payment_method === method)
      .sort((a, b) => b.payment_date.localeCompare(a.payment_date));

    document.getElementById("paymentsTable").innerHTML = rows.length
      ? `<table><thead><tr><th>ID</th><th>Invoice #</th><th>Client</th><th>Date</th><th class="num">Amount Paid</th><th>Method</th><th>Reference</th><th>Actions</th></tr></thead><tbody>
          ${rows.map((p) => {
            const inv = state.invoices.find((i) => i.invoice_id === p.invoice_id);
            const enriched = inv ? enrichInvoice(inv) : null;
            return `<tr>
              <td>#${p.payment_id}</td>
              <td><strong>${esc(enriched ? enriched.invoice_number : "-")}</strong></td>
              <td>${esc(enriched ? enriched.client_name : "-")}</td>
              <td>${esc(p.payment_date)}</td>
              <td class="num"><strong>${fmtMoney(p.amount_paid)}</strong></td>
              <td>${esc(p.payment_method)}</td>
              <td>${esc(p.reference_code || "-")}</td>
              <td class="actions-cell">
                <button class="btn btn-danger btn-sm" data-delete-payment="${p.payment_id}">Delete</button>
              </td>
            </tr>`;
          }).join("")}
         </tbody></table>`
      : `<div class="empty-state">No payments match this filter.</div>`;
  }

  function renderSearch(keyword) {
    const term = String(keyword || "").trim().toLowerCase();
    const container = document.getElementById("searchResultsContainer");
    if (!term) {
      container.innerHTML = `<div class="empty-state">Enter a keyword above to search across Clients, Gigs, Invoices, and Payments.</div>`;
      return;
    }

    const clients = state.clients.filter((c) =>
      [c.name, c.company, c.email, c.address].some((v) => String(v || "").toLowerCase().includes(term))
    );
    const gigs = state.gigs.filter((g) => {
      const c = getClient(g.client_id);
      return [g.title, g.category, g.description, c ? c.name : ""].some((v) => String(v || "").toLowerCase().includes(term));
    });
    const invoices = state.invoices.map(enrichInvoice).filter((i) =>
      [i.invoice_number, i.client_name, i.gig_title, i.notes, i.status].some((v) => String(v || "").toLowerCase().includes(term))
    );
    const payments = state.payments.filter((p) => {
      const inv = state.invoices.find((i) => i.invoice_id === p.invoice_id);
      return [p.reference_code, p.payment_method, p.notes, inv ? inv.invoice_number : ""].some((v) => String(v || "").toLowerCase().includes(term));
    });

    const totalMatches = clients.length + gigs.length + invoices.length + payments.length;
    if (!totalMatches) {
      container.innerHTML = `<div class="empty-state">No matches found for "<strong>${esc(keyword)}</strong>".</div>`;
      return;
    }

    container.innerHTML = `
      <p style="margin-bottom:14px;font-size:13px;color:var(--text-muted)">Found <strong>${totalMatches}</strong> matching record(s) for "<strong>${esc(keyword)}</strong>".</p>
      <h4 style="margin:12px 0 6px;font-size:13px">Clients (${clients.length})</h4>
      ${clients.length ? `<table><thead><tr><th>Name</th><th>Company</th><th>Email</th></tr></thead><tbody>${clients.map((c) => `<tr><td><strong>${esc(c.name)}</strong></td><td>${esc(c.company || "-")}</td><td>${esc(c.email)}</td></tr>`).join("")}</tbody></table>` : `<div class="empty-state">No matching clients.</div>`}
      <h4 style="margin:18px 0 6px;font-size:13px">Gigs (${gigs.length})</h4>
      ${gigs.length ? `<table><thead><tr><th>Title</th><th>Client</th><th>Category</th><th class="num">Rate</th><th>Status</th></tr></thead><tbody>${gigs.map((g) => `<tr><td><strong>${esc(g.title)}</strong></td><td>${esc((getClient(g.client_id) || {}).name || "-")}</td><td>${esc(g.category)}</td><td class="num">${fmtMoney(g.agreed_rate)}</td><td>${statusBadge(g.status)}</td></tr>`).join("")}</tbody></table>` : `<div class="empty-state">No matching gigs.</div>`}
      <h4 style="margin:18px 0 6px;font-size:13px">Invoices (${invoices.length})</h4>
      ${invoices.length ? `<table><thead><tr><th>Invoice #</th><th>Client</th><th>Gig</th><th class="num">Amount</th><th>Status</th></tr></thead><tbody>${invoices.map((i) => `<tr><td><strong>${esc(i.invoice_number)}</strong></td><td>${esc(i.client_name)}</td><td>${esc(i.gig_title)}</td><td class="num">${fmtMoney(i.amount)}</td><td>${statusBadge(i.status)}</td></tr>`).join("")}</tbody></table>` : `<div class="empty-state">No matching invoices.</div>`}
      <h4 style="margin:18px 0 6px;font-size:13px">Payments (${payments.length})</h4>
      ${payments.length ? `<table><thead><tr><th>Date</th><th>Invoice #</th><th class="num">Amount</th><th>Method</th><th>Ref</th></tr></thead><tbody>${payments.map((p) => { const inv = state.invoices.find((i) => i.invoice_id === p.invoice_id); return `<tr><td>${esc(p.payment_date)}</td><td>${esc(inv ? inv.invoice_number : "-")}</td><td class="num">${fmtMoney(p.amount_paid)}</td><td>${esc(p.payment_method)}</td><td>${esc(p.reference_code || "-")}</td></tr>`; }).join("")}</tbody></table>` : `<div class="empty-state">No matching payments.</div>`}
    `;
  }

  function renderAll() {
    updateBadges();
    renderDashboard();
    renderGigs();
    renderClients();
    renderInvoices();
    renderPayments();
    if (currentView === "search") {
      renderSearch(document.getElementById("searchViewInput").value);
    }
  }

  // Navigation
  const viewMeta = {
    dashboard: ["Overview & Reports", "Total earnings, monthly income reports, and overdue payment tracking", "+ New Gig", () => openGigModal()],
    gigs: ["Freelance Gigs", "Add, view, update, and delete client projects", "+ Add Gig", () => openGigModal()],
    clients: ["Clients", "Store and manage client contact details", "+ Add Client", () => openClientModal()],
    invoices: ["Invoices", "Create and manage invoices linked to freelance gigs", "+ Create Invoice", () => openInvoiceModal()],
    payments: ["Payments", "Track paid, partial, pending, and overdue payments", "+ Record Payment", () => openPaymentModal()],
    search: ["Search Records", "Search across clients, gigs, invoices, and payments", "+ New Gig", () => openGigModal()],
    sql: ["SQL Reference", "Underlying SQLite schema, CRUD, and analytical reporting queries", "+ New Gig", () => openGigModal()]
  };

  function switchView(view) {
    currentView = view;
    document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
    document.getElementById(`view-${view}`).classList.add("active");
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
    const meta = viewMeta[view];
    document.getElementById("viewHeading").textContent = meta[0];
    document.getElementById("viewSubtitle").textContent = meta[1];
    const quickBtn = document.getElementById("btnQuickAdd");
    quickBtn.textContent = meta[2];
    quickBtn.onclick = meta[3];
    renderAll();
  }

  // Modal helpers
  function openModal(title, submitText, fieldsHtml, handler) {
    document.getElementById("modalTitle").textContent = title;
    document.getElementById("modalSubmit").textContent = submitText;
    document.getElementById("modalFields").innerHTML = fieldsHtml;
    const errEl = document.getElementById("formError");
    errEl.classList.remove("show");
    errEl.textContent = "";
    onModalSubmit = handler;
    document.getElementById("modalBackdrop").classList.add("open");
  }

  function closeModal() {
    document.getElementById("modalBackdrop").classList.remove("open");
    onModalSubmit = null;
  }

  function showFormError(msg) {
    const errEl = document.getElementById("formError");
    errEl.textContent = msg;
    errEl.classList.add("show");
  }

  // CRUD Modals
  function openClientModal(existing = null) {
    openModal(
      existing ? `Edit Client #${existing.client_id}` : "Add New Client",
      existing ? "Update Client" : "Save Client",
      `
        <div class="form-field"><label>Name *</label><input name="name" required value="${esc(existing ? existing.name : "")}" /></div>
        <div class="form-field"><label>Company</label><input name="company" value="${esc(existing ? existing.company || "" : "")}" /></div>
        <div class="form-field"><label>Email *</label><input name="email" type="email" required value="${esc(existing ? existing.email : "")}" /></div>
        <div class="form-field"><label>Phone</label><input name="phone" value="${esc(existing ? existing.phone || "" : "")}" /></div>
        <div class="form-field full"><label>Address</label><input name="address" value="${esc(existing ? existing.address || "" : "")}" /></div>
      `,
      (fd) => {
        const name = fd.get("name").trim();
        const email = fd.get("email").trim();
        if (!name || !email) return showFormError("Name and email are required.");
        const dup = state.clients.find((c) => c.email.toLowerCase() === email.toLowerCase() && (!existing || c.client_id !== existing.client_id));
        if (dup) return showFormError("A client with this email already exists.");
        if (existing) {
          Object.assign(existing, { name, email, company: fd.get("company").trim(), phone: fd.get("phone").trim(), address: fd.get("address").trim() });
          toast("Client updated.");
        } else {
          state.clients.push({
            client_id: state.nextIds.clients++,
            name, email,
            company: fd.get("company").trim(),
            phone: fd.get("phone").trim(),
            address: fd.get("address").trim(),
            created_date: todayISO()
          });
          toast("Client added.");
        }
        saveState(); closeModal(); renderAll();
      }
    );
  }

  function openGigModal(existing = null) {
    if (!state.clients.length) return toast("Add a client first before creating a gig.", true);
    const clientOpts = state.clients.map((c) => `<option value="${c.client_id}" ${existing && existing.client_id === c.client_id ? "selected" : ""}>${esc(c.name)}</option>`).join("");
    const statusOpts = GIG_STATUSES.map((s) => `<option value="${s}" ${existing && existing.status === s ? "selected" : ""}>${s}</option>`).join("");
    openModal(
      existing ? `Edit Gig #${existing.gig_id}` : "Add New Gig",
      existing ? "Update Gig" : "Save Gig",
      `
        <div class="form-field full"><label>Title *</label><input name="title" required value="${esc(existing ? existing.title : "")}" /></div>
        <div class="form-field"><label>Client *</label><select name="client_id" required>${clientOpts}</select></div>
        <div class="form-field"><label>Category *</label><input name="category" required placeholder="Web Development" value="${esc(existing ? existing.category : "")}" /></div>
        <div class="form-field"><label>Agreed Rate ($) *</label><input name="agreed_rate" type="number" step="0.01" min="0" required value="${esc(existing ? existing.agreed_rate : "")}" /></div>
        <div class="form-field"><label>Status *</label><select name="status">${statusOpts}</select></div>
        <div class="form-field"><label>Start Date *</label><input name="start_date" type="date" required value="${esc(existing ? existing.start_date : todayISO())}" /></div>
        <div class="form-field"><label>End Date</label><input name="end_date" type="date" value="${esc(existing ? existing.end_date || "" : "")}" /></div>
        <div class="form-field full"><label>Description</label><textarea name="description" rows="2">${esc(existing ? existing.description || "" : "")}</textarea></div>
      `,
      (fd) => {
        const start = fd.get("start_date");
        const end = fd.get("end_date");
        const rate = parseFloat(fd.get("agreed_rate"));
        if (Number.isNaN(rate) || rate < 0) return showFormError("Agreed rate must be 0 or greater.");
        if (end && end < start) return showFormError("End date cannot be earlier than start date.");
        const payload = {
          client_id: Number(fd.get("client_id")),
          title: fd.get("title").trim(),
          category: fd.get("category").trim(),
          agreed_rate: rate,
          status: fd.get("status"),
          start_date: start,
          end_date: end,
          description: fd.get("description").trim()
        };
        if (existing) {
          Object.assign(existing, payload);
          toast("Gig updated.");
        } else {
          state.gigs.push({ gig_id: state.nextIds.gigs++, ...payload });
          toast("Gig added.");
        }
        saveState(); closeModal(); renderAll();
      }
    );
  }

  function openInvoiceModal(existing = null) {
    if (!state.gigs.length) return toast("Add a gig first before creating an invoice.", true);
    const gigOpts = state.gigs.map((g) => `<option value="${g.gig_id}" ${existing && existing.gig_id === g.gig_id ? "selected" : ""}>${esc(g.title)}</option>`).join("");
    const defaultDue = new Date(Date.now() + 14 * 86400000).toISOString().slice(0, 10);
    openModal(
      existing ? `Edit Invoice ${existing.invoice_number}` : "Create Invoice",
      existing ? "Update Invoice" : "Create Invoice",
      `
        <div class="form-field"><label>Invoice Number *</label><input name="invoice_number" required value="${esc(existing ? existing.invoice_number : nextInvoiceNumber())}" /></div>
        <div class="form-field"><label>Gig *</label><select name="gig_id" required>${gigOpts}</select></div>
        <div class="form-field"><label>Issue Date *</label><input name="issue_date" type="date" required value="${esc(existing ? existing.issue_date : todayISO())}" /></div>
        <div class="form-field"><label>Due Date *</label><input name="due_date" type="date" required value="${esc(existing ? existing.due_date : defaultDue)}" /></div>
        <div class="form-field full"><label>Amount ($) *</label><input name="amount" type="number" step="0.01" min="0.01" required value="${esc(existing ? existing.amount : "")}" /></div>
        <div class="form-field full"><label>Notes</label><textarea name="notes" rows="2">${esc(existing ? existing.notes || "" : "")}</textarea></div>
      `,
      (fd) => {
        const invNum = fd.get("invoice_number").trim();
        const issue = fd.get("issue_date");
        const due = fd.get("due_date");
        const amount = parseFloat(fd.get("amount"));
        if (due < issue) return showFormError("Due date cannot be earlier than issue date.");
        if (Number.isNaN(amount) || amount <= 0) return showFormError("Amount must be greater than zero.");
        const dup = state.invoices.find((i) => i.invoice_number === invNum && (!existing || i.invoice_id !== existing.invoice_id));
        if (dup) return showFormError("Invoice number already exists.");
        const payload = {
          gig_id: Number(fd.get("gig_id")),
          invoice_number: invNum,
          issue_date: issue,
          due_date: due,
          amount,
          notes: fd.get("notes").trim()
        };
        if (existing) {
          Object.assign(existing, payload);
          toast("Invoice updated.");
        } else {
          state.invoices.push({ invoice_id: state.nextIds.invoices++, ...payload });
          toast("Invoice created.");
        }
        saveState(); closeModal(); renderAll();
      }
    );
  }

  function openPaymentModal(preselectInvoiceId = null) {
    const unpaid = state.invoices.map(enrichInvoice).filter((i) => i.balance_due > 0.005);
    if (!unpaid.length) return toast("All invoices are already paid.");
    const selectedId = preselectInvoiceId ? Number(preselectInvoiceId) : unpaid[0].invoice_id;
    const selectedInv = unpaid.find((i) => i.invoice_id === selectedId) || unpaid[0];
    const invOpts = unpaid.map((i) => `<option value="${i.invoice_id}" ${i.invoice_id === selectedInv.invoice_id ? "selected" : ""}>${esc(i.invoice_number)} — ${esc(i.client_name)} (${fmtMoney(i.balance_due)} due)</option>`).join("");
    const methodOpts = PAYMENT_METHODS.map((m) => `<option value="${m}">${m}</option>`).join("");
    openModal(
      "Record Payment",
      "Save Payment",
      `
        <div class="form-field full"><label>Invoice *</label><select name="invoice_id" required>${invOpts}</select></div>
        <div class="form-field"><label>Payment Date *</label><input name="payment_date" type="date" required value="${todayISO()}" /></div>
        <div class="form-field"><label>Amount Paid ($) *</label><input name="amount_paid" type="number" step="0.01" min="0.01" required value="${selectedInv.balance_due.toFixed(2)}" /></div>
        <div class="form-field"><label>Method *</label><select name="payment_method">${methodOpts}</select></div>
        <div class="form-field"><label>Reference Code</label><input name="reference_code" placeholder="UPI- / WIRE- / TXN-" /></div>
        <div class="form-field full"><label>Notes</label><textarea name="notes" rows="2"></textarea></div>
      `,
      (fd) => {
        const invId = Number(fd.get("invoice_id"));
        const inv = enrichInvoice(state.invoices.find((i) => i.invoice_id === invId));
        const amt = parseFloat(fd.get("amount_paid"));
        if (Number.isNaN(amt) || amt <= 0) return showFormError("Payment amount must be greater than zero.");
        if (amt > inv.balance_due + 0.005) return showFormError(`Amount exceeds remaining balance (${fmtMoney(inv.balance_due)}).`);
        state.payments.push({
          payment_id: state.nextIds.payments++,
          invoice_id: invId,
          payment_date: fd.get("payment_date"),
          amount_paid: amt,
          payment_method: fd.get("payment_method"),
          reference_code: fd.get("reference_code").trim(),
          notes: fd.get("notes").trim()
        });
        saveState(); closeModal(); renderAll();
        toast(`Recorded ${fmtMoney(amt)} for ${inv.invoice_number}.`);
      }
    );
  }

  function exportMonthlyCsv() {
    const year = document.getElementById("reportYearFilter").value;
    const rows = getMonthlyRows(year);
    const lines = ["Month,Payments,Total Earned,Average Payment"];
    rows.forEach((r) => lines.push(`${r.month},${r.count},${r.total.toFixed(2)},${r.avg.toFixed(2)}`));
    const blob = new Blob([lines.join("\n") + "\n"], { type: "text/csv;charset=utf-8;" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = year ? `monthly_earnings_${year}.csv` : "monthly_earnings_report.csv";
    a.click();
    URL.revokeObjectURL(a.href);
    toast("Monthly report CSV downloaded.");
  }

  // Event wiring
  document.getElementById("sidebarNav").addEventListener("click", (e) => {
    const btn = e.target.closest(".nav-btn");
    if (btn && btn.dataset.view) switchView(btn.dataset.view);
  });

  document.getElementById("btnQuickAdd").onclick = () => openGigModal();
  document.getElementById("btnAddGig").onclick = () => openGigModal();
  document.getElementById("btnAddClient").onclick = () => openClientModal();
  document.getElementById("btnAddInvoice").onclick = () => openInvoiceModal();
  document.getElementById("btnAddPayment").onclick = () => openPaymentModal();
  document.getElementById("btnExportCsv").onclick = exportMonthlyCsv;
  document.getElementById("btnExportCsvTop").onclick = exportMonthlyCsv;

  document.getElementById("btnResetData").onclick = () => {
    if (!confirm("Reset all records back to the original sample dataset?")) return;
    state = defaultData();
    saveState();
    renderAll();
    toast("Sample data restored.");
  };

  document.getElementById("reportYearFilter").onchange = renderDashboard;
  document.getElementById("gigStatusFilter").onchange = renderGigs;
  document.getElementById("invoiceStatusFilter").onchange = renderInvoices;
  document.getElementById("paymentMethodFilter").onchange = renderPayments;

  document.getElementById("globalSearch").addEventListener("input", (e) => {
    const val = e.target.value;
    document.getElementById("searchViewInput").value = val;
    if (val.trim()) {
      switchView("search");
      renderSearch(val);
    }
  });
  document.getElementById("searchViewInput").addEventListener("input", (e) => {
    document.getElementById("globalSearch").value = e.target.value;
    renderSearch(e.target.value);
  });

  document.getElementById("modalClose").onclick = closeModal;
  document.getElementById("modalCancel").onclick = closeModal;
  document.getElementById("modalBackdrop").addEventListener("click", (e) => {
    if (e.target.id === "modalBackdrop") closeModal();
  });
  document.getElementById("modalForm").addEventListener("submit", (e) => {
    e.preventDefault();
    if (onModalSubmit) onModalSubmit(new FormData(e.target));
  });

  // Delegated table action buttons
  document.addEventListener("click", (e) => {
    const t = e.target;
    if (t.dataset.editGig) return openGigModal(getGig(t.dataset.editGig));
    if (t.dataset.deleteGig) {
      const gid = Number(t.dataset.deleteGig);
      if (state.invoices.some((i) => i.gig_id === gid)) {
        return toast("Cannot delete gig with existing invoices (ON DELETE RESTRICT).", true);
      }
      if (!confirm("Delete this gig?")) return;
      state.gigs = state.gigs.filter((g) => g.gig_id !== gid);
      saveState(); renderAll(); toast("Gig deleted.");
    }
    if (t.dataset.editClient) return openClientModal(getClient(t.dataset.editClient));
    if (t.dataset.deleteClient) {
      const cid = Number(t.dataset.deleteClient);
      if (state.gigs.some((g) => g.client_id === cid)) {
        return toast("Cannot delete client with existing gigs (ON DELETE RESTRICT).", true);
      }
      if (!confirm("Delete this client?")) return;
      state.clients = state.clients.filter((c) => c.client_id !== cid);
      saveState(); renderAll(); toast("Client deleted.");
    }
    if (t.dataset.editInvoice) {
      const inv = state.invoices.find((i) => i.invoice_id === Number(t.dataset.editInvoice));
      return openInvoiceModal(inv);
    }
    if (t.dataset.deleteInvoice) {
      const iid = Number(t.dataset.deleteInvoice);
      if (!confirm("Delete this invoice and its associated payments (ON DELETE CASCADE)?")) return;
      state.payments = state.payments.filter((p) => p.invoice_id !== iid);
      state.invoices = state.invoices.filter((i) => i.invoice_id !== iid);
      saveState(); renderAll(); toast("Invoice deleted.");
    }
    if (t.dataset.payInvoice) return openPaymentModal(Number(t.dataset.payInvoice));
    if (t.dataset.deletePayment) {
      const pid = Number(t.dataset.deletePayment);
      if (!confirm("Delete this payment? Invoice status will recalculate.")) return;
      state.payments = state.payments.filter((p) => p.payment_id !== pid);
      saveState(); renderAll(); toast("Payment deleted.");
    }
  });

  renderAll();
})();
