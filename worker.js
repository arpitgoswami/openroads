const SCHEMA = `CREATE TABLE IF NOT EXISTS page_views (date TEXT PRIMARY KEY, count INTEGER NOT NULL DEFAULT 0);`;

function today() {
  return new Date().toISOString().slice(0, 10);
}

async function track(env) {
  if (!env.DB) return;
  try {
    await env.DB.prepare(SCHEMA).run();
    await env.DB.prepare(
      `INSERT INTO page_views (date, count) VALUES (?, 1)
       ON CONFLICT(date) DO UPDATE SET count = count + 1`
    ).bind(today()).run();
  } catch (e) {
    // ignore tracking errors
  }
}

async function renderStats(env) {
  let rows = [];
  if (env.DB) {
    try {
      await env.DB.prepare(SCHEMA).run();
      const r = await env.DB.prepare(
        `SELECT date, count FROM page_views ORDER BY date DESC LIMIT 30`
      ).all();
      rows = r.results || [];
    } catch (e) {
      rows = [];
    }
  }
  const total = rows.reduce((a, r) => a + (r.count || 0), 0);
  const max = rows.reduce((a, r) => Math.max(a, r.count || 0), 1);
  const bars = rows
    .slice()
    .reverse()
    .map((r) => {
      const h = Math.round(((r.count || 0) / max) * 100);
      return `<div class="bar" title="${r.date}: ${r.count}">
        <div class="fill" style="height:${h}%"></div>
        <span class="lbl">${r.date.slice(5)}</span>
      </div>`;
    })
    .join("");
  const tableRows = rows
    .map((r) => `<tr><td>${r.date}</td><td>${r.count}</td></tr>`)
    .join("");
  const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Open Roads — Stats</title>
<style>
  body{margin:0;font-family:system-ui,-apple-system,sans-serif;background:#0b0f1a;color:#e6eaf2;padding:24px}
  h1{margin:0 0 4px;font-size:22px}
  .sub{color:#8a93a6;font-size:13px;margin-bottom:20px}
  .card{background:#141a2a;border:1px solid #232b40;border-radius:12px;padding:20px;margin-bottom:16px}
  .kpi{font-size:36px;font-weight:700}
  .chart{display:flex;align-items:flex-end;gap:6px;height:140px;margin-top:12px}
  .bar{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;min-width:0}
  .fill{width:100%;background:linear-gradient(180deg,#5b8def,#3a6fd8);border-radius:4px 4px 0 0;min-height:2px}
  .lbl{font-size:9px;color:#8a93a6;transform:rotate(-45deg);transform-origin:center;white-space:nowrap;margin-top:2px}
  table{width:100%;border-collapse:collapse;font-size:13px}
  th,td{padding:8px 6px;text-align:left;border-bottom:1px solid #232b40}
  th{color:#8a93a6;font-weight:600}
  a{color:#5b8def;text-decoration:none}
  .back{display:inline-block;margin-bottom:16px}
</style>
</head>
<body>
<a class="back" href="/">← back to game</a>
<h1>Open Roads stats</h1>
<div class="sub">Page views per day (last 30 days)</div>
<div class="card">
  <div class="kpi">${total}</div>
  <div class="sub" style="margin:0">total views in window</div>
  <div class="chart">${bars || '<div style="color:#8a93a6">no data yet</div>'}</div>
</div>
<div class="card">
  <table>
    <thead><tr><th>Date</th><th>Views</th></tr></thead>
    <tbody>${tableRows || '<tr><td colspan="2" style="color:#8a93a6">no data yet</td></tr>'}</tbody>
  </table>
</div>
</body>
</html>`;
  return new Response(html, {
    headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" },
  });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/stats") {
      return renderStats(env);
    }

    // track page views (navigation-like requests)
    const isNav =
      request.method === "GET" &&
      (url.pathname === "/" || !url.pathname.split("/").pop().includes("."));
    if (isNav && env.DB) {
      if (ctx && typeof ctx.waitUntil === "function") {
        ctx.waitUntil(track(env));
      } else {
        await track(env);
      }
    }

    if (env.ASSETS) {
      const res = await env.ASSETS.fetch(request);
      if (res.status !== 404) return res;
      return env.ASSETS.fetch(new Request(new URL("/index.html", request.url), request));
    }
    return new Response("Not found", { status: 404 });
  },
};
