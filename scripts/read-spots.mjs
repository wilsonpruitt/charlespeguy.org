// Read the garbled spots off the page images. node scripts/read-spots.mjs DIR MODEL CAP_USD [--count] [--limit N]
// The key comes from the Keychain. Stops before a request that could take DIR's total spend past CAP_USD.
import Anthropic from "@anthropic-ai/sdk";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
const [dir, model, capArg, ...rest] = process.argv.slice(2), cap = Number(capArg);
const PRICE = { "claude-opus-5-6": [4, 20], "claude-sonnet-5-6": [2, 10] }[model], MAX = 4000;
if (!PRICE || !(cap > 0)) throw new Error("usage: DIR MODEL CAP");
const api = new Anthropic({ apiKey: execFileSync("security", ["find-generic-password", "-s", "anthropic-api", "-w"], { encoding: "utf8" }).trim(), maxRetries: 2 });
const system = `You check the text of a French journal printed 1900-1914 (Cahiers de la Quinzaine) against the photograph of its page.
Each numbered item is an extract of our text. The part in [[double brackets]] may be wrong; the words around it only show you where to look and may contain errors too.
For each item give "printed": exactly what the page prints in place of the bracketed part, and nothing from outside the brackets.
- Copy the printer: spelling, accents, capitals, punctuation, names, even if they look like mistakes. Do not modernise, correct or complete.
- Join a word divided at a line end; keep the hyphen only when the word itself has one. Write a line break inside the part as a space.
- If the page prints nothing there (a speck, a page number, a running head, a printer's signature), "printed" is "".
- If the bracketed part is already right, repeat it.
- "sure" is false when the page is not legible there, the passage is not on this page, or you are guessing.`;
const schema = { type: "object", additionalProperties: false, required: ["items"], properties: { items: { type: "array", items: { type: "object", additionalProperties: false, required: ["id", "printed", "sure"], properties: { id: { type: "integer" }, printed: { type: "string" }, sure: { type: "boolean" } } } } } };
const params = (j) => ({ model, system, messages: [{ role: "user", content: [
  { type: "image", source: { type: "base64", media_type: "image/jpeg", data: fs.readFileSync(`${dir}/${j.image}`).toString("base64") } },
  { type: "text", text: j.spots.map((s) => `${s.id}. ${s.text.replace(/\s+/g, " ")}`).join("\n") }] }], thinking: { type: "adaptive" }, output_config: { effort: "low", format: { type: "json_schema", schema } } });
let jobs = JSON.parse(fs.readFileSync(`${dir}/pages.json`, "utf8")); const lim = rest.indexOf("--limit"); if (lim >= 0) jobs = jobs.slice(0, Number(rest[lim + 1]));
if (rest.includes("--count")) {
  const t = (await Promise.all(jobs.slice(0, 6).map((j) => api.messages.countTokens(params(j))))).map((r) => r.input_tokens);
  console.log("input tokens per page", t, "input cost for all", ((t.reduce((a, b) => a + b) / t.length) * jobs.length * PRICE[0] / 1e6).toFixed(3)); process.exit();
}
// --batch N: send the next N pages whose image is on disk, at half price. --poll: collect whatever has ended.
// State is DIR/batches.json; a page already in a batch is never sent again. DIR/sending marks a send whose outcome is unknown.
if (rest.includes("--batch") || rest.includes("--poll")) {
  const sf = `${dir}/batches.json`, rf = `${dir}/${model}.json`, flag = `${dir}/sending`;
  const st = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, "utf8")) : [], res = fs.existsSync(rf) ? JSON.parse(fs.readFileSync(rf, "utf8")) : {};
  const save = () => { fs.writeFileSync(rf, JSON.stringify(res)); fs.writeFileSync(sf, JSON.stringify(st, null, 1)); };
  if (rest.includes("--poll")) for (const b of st.filter((b) => !b.done)) {
    const r = await api.messages.batches.retrieve(b.id); console.log(b.id, r.processing_status, JSON.stringify(r.request_counts));
    if (r.processing_status !== "ended") continue;
    b.usd = 0; b.bad = {};
    for await (const it of await api.messages.batches.results(b.id)) {
      if (it.result.type !== "succeeded") { b.bad[it.custom_id] = it.result.type; continue; }
      const m = it.result.message, u = m.usage;
      b.usd += ((u.input_tokens + (u.cache_creation_input_tokens ?? 0) * 1.25 + (u.cache_read_input_tokens ?? 0) * 0.1) * PRICE[0] + u.output_tokens * PRICE[1]) / 2e6;
      try { if (m.stop_reason !== "end_turn") throw 0; res[it.custom_id] = JSON.parse(m.content.filter((c) => c.type === "text").map((c) => c.text).join("")).items; }
      catch { b.bad[it.custom_id] = m.stop_reason; }
    }
    b.done = true; save();
  }
  const fin = st.filter((b) => b.done), spent = fin.reduce((a, b) => a + b.usd, 0), n = fin.reduce((a, b) => a + b.ids.length, 0);
  const each = n ? spent / n : 0.013, open = st.filter((b) => !b.done).reduce((a, b) => a + b.ids.length, 0);
  console.log(`spent $${spent.toFixed(2)} on ${n} pages ($${each.toFixed(4)} each) | waiting ${open} | read ${Object.keys(res).length} of ${jobs.length} | not usable`, JSON.stringify(Object.assign({}, ...fin.map((b) => b.bad))).slice(0, 600));
  if (rest.includes("--batch")) {
    if (fs.existsSync(flag)) throw new Error(`${flag} exists: an earlier send did not report back. Check the batch list before sending more.`);
    const sent = new Set(st.flatMap((b) => b.ids)), ok = (j) => { try { const f = fs.readFileSync(`${dir}/${j.image}`); return f.length > 5000 && f.at(-2) === 0xff && f.at(-1) === 0xd9; } catch { return false; } };
    let mb = 0; // a batch may be 256 MB, and base64 adds a third
    const W = jobs.filter((j) => !sent.has(j.id) && ok(j)).slice(0, Number(rest[rest.indexOf("--batch") + 1])).filter((j) => (mb += fs.statSync(`${dir}/${j.image}`).size / 1e6) < 165);
    const worst = spent + (open + W.length) * each * 1.3; console.log(`sending ${W.length}; total would be at most about $${worst.toFixed(2)}`);
    if (!W.length || worst > cap) throw new Error("nothing to send, or over the cap");
    fs.writeFileSync(flag, W.map((j) => j.id).join(" "));
    const b = await api.messages.batches.create({ requests: W.map((j) => ({ custom_id: j.id, params: { ...params(j), max_tokens: MAX } })) }, { maxRetries: 0, timeout: 9e5 });
    st.push({ id: b.id, created: b.created_at, ids: W.map((j) => j.id) }); save(); fs.unlinkSync(flag); console.log("sent", b.id);
  }
  process.exit();
}
const ledger = `${dir}/spend.json`, spend = fs.existsSync(ledger) ? JSON.parse(fs.readFileSync(ledger, "utf8")) : [];
const total = () => spend.reduce((a, s) => a + s.usd, 0); let held = 0;
const out = `${dir}/${model}.json`, done = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, "utf8")) : {};
const WORST = (12000 * PRICE[0] + MAX * PRICE[1]) / 1e6, queue = jobs.filter((j) => !done[j.image]); let stopped = false;
await Promise.all(Array.from({ length: 5 }, async () => {
  for (let j; !stopped && (j = queue.shift()); ) {
    while (held && total() + held + WORST > cap) await new Promise((r) => setTimeout(r, 500));
    if (total() + held + WORST > cap) { stopped = true; break; }
    held += WORST;
    try {
      const m = await api.messages.stream({ ...params(j), max_tokens: MAX }).finalMessage(), u = m.usage;
      const inp = u.input_tokens + (u.cache_creation_input_tokens ?? 0) * 1.25 + (u.cache_read_input_tokens ?? 0) * 0.1;
      spend.push({ model, image: j.image, in: u.input_tokens, out: u.output_tokens, usd: (inp * PRICE[0] + u.output_tokens * PRICE[1]) / 1e6 });
      fs.writeFileSync(ledger, JSON.stringify(spend));
      if (m.stop_reason !== "end_turn") { console.log(j.image, "stopped:", m.stop_reason); continue; }
      done[j.image] = JSON.parse(m.content.filter((b) => b.type === "text").map((b) => b.text).join("")).items;
      fs.writeFileSync(out, JSON.stringify(done, null, 1));
    } catch (e) { console.log(j.image, "failed:", e.message?.slice(0, 200)); spend.push({ model, image: j.image, failed: true, usd: 0 }); if (e.status && e.status < 500 && e.status !== 429) stopped = true; }
    finally { held -= WORST; }
  }
}));
const mine = spend.filter((s) => s.model === model && !s.failed);
console.log(model, "pages read", Object.keys(done).length, "of", jobs.length, "| $ per page", (mine.reduce((a, s) => a + s.usd, 0) / mine.length).toFixed(4), "| avg in/out", Math.round(mine.reduce((a, s) => a + s.in, 0) / mine.length), Math.round(mine.reduce((a, s) => a + s.out, 0) / mine.length), "| total spent", total().toFixed(3), stopped ? "| STOPPED at the cap or on an error" : "");
