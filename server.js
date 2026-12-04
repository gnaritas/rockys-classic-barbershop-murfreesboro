// Rocky's Classic Barbershop — Murfreesboro TN — v2 lane template (static public/ + contact form relay).
// Derived from the ivy-on-spring lineage (canonical bare funnel prints, 2026-12-03); stdlib-only server. No third-party JS served to visitors.
const http = require("http");
const path = require("path");
const fs = require("fs");
const PUB = path.join(__dirname, "public");
const PORT = process.env.PORT || 8080;
const SITE = "Rocky's Classic Barbershop";

// Contact-form relay goes through Brevo's HTTP API over 443 — plain fetch, no nodemailer,
// no SMTP port. Railway egress kills Gmail 587/465 AND Brevo SMTP:587 (connect timeouts,
// proven 2026-11-13 on songbird/the-plain-bar). Needs env BREVO_API_KEY + BREVO_RELAY_TO.
// Missing BREVO_RELAY_TO = dry-run: the submission is accepted, nothing is sent.
const BREVO_URL = "https://api.brevo.com/v3/smtp/email";
const BREVO_KEY = process.env.BREVO_API_KEY || "";
const RELAY_TO = process.env.BREVO_RELAY_TO || "";
const ASSETS = {
  ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml", ".png": "image/png", ".gif": "image/gif",
  ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
  ".xml": "application/xml", ".txt": "text/plain; charset=utf-8", ".ico": "image/x-icon",
};
function esc(s) { return String(s || "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function log(...a) { console.log(new Date().toISOString(), ...a); }

// Pixel + funnel instrumentation. Canonical shapes (websites-build SKILL "Canonical OPEN/CLICK
// funnel lines" — t_cad1f16e 2026-11-28): `OPEN <label> {"t":"<token>",...}` and
// `CLICK <label> {"c":"<utm_content>",...}` — JSON after the prefix, ts an ISO string, BARE
// console.log (the log() ISO-prefix helper breaks funnel_aggregate's startswith — ivy lesson).
// Token parse MUST NOT use req.query (plain node http has no req.query).
// funnel_aggregate buckets by Railway SERVICE name; the label is cosmetic.
function sp(req) { return new URLSearchParams((req.url || "").split("?")[1] || ""); }
function isoNow() { return new Date().toISOString(); }
function shortUA(req) { return ((req.headers["user-agent"] || "") + "").slice(0, 60); }
function openLog(req) { return `OPEN ${SITE} {"t":"${sp(req).get("t") || "none"}","ua":"${shortUA(req)}","ts":"${isoNow()}"}`; }
function clickLog(req, qs) {
  return `CLICK ${SITE} {"c":"${qs.get("utm_content") || "none"}","path":"${(req.url || "").split("?")[0]}","ua":"${shortUA(req)}","ip":"${((req.socket && req.socket.remoteAddress) || "") + ""}","ref":"${((req.headers["referer"] || "") + "").slice(0, 80)}","ts":"${isoNow()}"}`;
}

// Form submissions: POST /contact with name, email, message fields (form-urlencoded).
// Relay via Brevo HTTP API; on success 303 -> /thanks, on failure 502 with honest copy.
async function handleContact(req, res) {
  let body = "";
  req.on("data", c => { body += c; if (body.length > 20000) req.destroy(); });
  req.on("end", async () => {
    const f = new URLSearchParams(body);
    const name = (f.get("name") || "").trim().slice(0, 120);
    const email = (f.get("email") || "").trim().slice(0, 160);
    const message = (f.get("message") || "").trim().slice(0, 4000);
    if (!name || !message) { res.writeHead(400, { "Content-Type": "text/html; charset=utf-8" }); return res.end("Missing name or message"); }
    console.log("CONTACT " + SITE + " " + JSON.stringify({ name, phone: (f.get("phone") || "").slice(0, 60), email, message: message.slice(0, 300), t: new Date().toISOString() }));
    const txt = `From: ${name} <${email || "not provided"}>\n\n${message}\n\n— sent via the Rocky's Classic Barbershop site`;
    try {
      if (!BREVO_KEY) throw new Error("missing BREVO_API_KEY");
      const r = await fetch(BREVO_URL, {
        method: "POST",
        headers: { "api-key": BREVO_KEY, "content-type": "application/json" },
        body: JSON.stringify({
          sender: { name: SITE, email: process.env.BREVO_FROM || "jarvis+websites@onsmalltalk.com" },
          to: [{ email: RELAY_TO || "jarvis+websites@onsmalltalk.com", name: SITE }],
          replyTo: email ? { email, name } : undefined,
          subject: `[${SITE} site note] ${name}`.slice(0, 120),
          textContent: txt,
        }),
      });
      if (!r.ok) { const e = await r.text(); throw new Error(`brevo ${r.status} ${e.slice(0, 300)}`); }
      console.log("MAILSENT " + SITE + " from " + (email || "no-email") + " bytes=" + txt.length + " dryrun=" + (RELAY_TO ? "false" : "true"));
      res.writeHead(303, { Location: "/thanks" }); res.end();
    } catch (e) {
      console.log("MAILERR " + SITE + " " + e.message);
      res.writeHead(502, { "Content-Type": "text/html; charset=utf-8" });
      res.end("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"robots\" content=\"noindex, nofollow\"><title>Note not sent — Rocky's Classic Barbershop</title></head><body style=\"font-family:Georgia,serif;background:#15161C;color:#F5F0E6;max-width:620px;margin:8vh auto;padding:0 22px;line-height:1.6\"><h1>Note not sent</h1><p style=\"color:#D8D2C4\">Something went wrong on our side. Please try again, or call the shop at (615) 900-8473.</p><p><a style=\"color:#F5F0E6\" href=\"/\">Back to the home page</a></p></body></html>");
    }
  });
}

function serveStatic(req, res) {
  let urlPath = decodeURIComponent((req.url || "/").split("?")[0]);
  if (urlPath === "/open") {
    console.log(openLog(req));
    res.writeHead(200, { "Content-Type": "image/gif", "Cache-Control": "no-store, max-age=0" });
    return res.end(fs.readFileSync(path.join(PUB, "pixel.gif")));
  }
  if (urlPath === "/healthz") { res.writeHead(200, { "Content-Type": "application/json" }); return res.end(JSON.stringify({ ok: true, site: SITE })); }
  if (urlPath === "/pixel.gif") { res.writeHead(200, { "Content-Type": "image/gif", "Cache-Control": "no-store, max-width=0" }); return res.end(fs.readFileSync(path.join(PUB, "pixel.gif"))); }
  const qs = sp(req);
  if (qs.get("utm_content") || [...qs.keys()].some(k => k.startsWith("utm_"))) console.log(clickLog(req, qs));
  let file = path.join(PUB, urlPath);
  let is404 = false;
  if (urlPath === "/404") is404 = true;
  // "/" with any query string (utm clicks, gclid…) must resolve to index.html —
  // the ivy-lineage endsWith branch produced PUB/.html → 404 body on /?utm_content=… (t_0f511cdc 2026-12-04)
  if (urlPath === "/") file = path.join(PUB, "index.html");
  else if (urlPath.endsWith("/")) file = path.join(PUB, urlPath.slice(0, -1) + ".html");
  else if (!path.extname(file)) file = file + ".html";
  if (!file.startsWith(PUB)) { res.writeHead(403); return res.end("forbidden"); }
  fs.readFile(file, (err, data) => {
    if (err) {
      file = path.join(PUB, "404.html");
      is404 = true;
    }
    fs.stat(file, (stErr, st) => {
      if (stErr || !st.isFile()) { res.writeHead(404, { "Content-Type": "text/plain" }); return res.end("not found"); }
      const etag = `"${st.mtimeMs.toString(16)}-${st.size.toString(16)}"`;
      const mime = path.extname(file) === ".html" ? "text/html; charset=utf-8" : (ASSETS[path.extname(file)] || "application/octet-stream");
      const headers = { "Content-Type": mime, "Cache-Control": "no-cache", "X-Robots-Tag": "noindex, nofollow", "Content-Length": st.size };
      const inm = req.headers["if-none-match"];
      if (inm && inm === etag) { res.writeHead(304, { "Cache-Control": "no-cache", "X-Robots-Tag": "noindex, nofollow" }); return res.end(); }
      res.writeHead(is404 ? 404 : 200, headers);
      fs.createReadStream(file).pipe(res);
    });
  });
}

const server = http.createServer((req, res) => {
  res.setHeader("x-robots-tag", "noindex, nofollow"); // demo-host noindex rule — server-level catch-all for ALL responses incl. 502/404/redirects (t_f5c4cb61)
  if (req.url === "/") { serveStatic({ url: "/index.html", socket: req.socket, headers: req.headers }, res); return; }
  if (req.method === "POST" && (req.url || "").split("?")[0] === "/contact") return handleContact(req, res);
  serveStatic(req, res);
});
server.listen(PORT, () => log(`listening ${PORT} ${SITE}`));
process.on("uncaughtException", e => { log(`fatal uncaught ${e && e.stack ? e.stack.replace(/\n/g, "\\n") : String(e)}`); process.exitCode = 1; });
process.on("unhandledRejection", e => { log(`fatal unhandled ${e && e.stack ? e.stack.replace(/\n/g, "\\n") : String(e)}`); process.exitCode = 1; });
