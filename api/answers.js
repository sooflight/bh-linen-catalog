// Fabric details admin: saves Simon's answers to private Vercel Blob storage.
// GET  /api/answers            -> all saved answers (needs x-pin header)
// POST /api/answers {id, values, note}          -> save an answer (status "saved")
// POST /api/answers {id, action: "applied", by} -> mark an answer pushed to Shopify
// POST /api/answers {id, action: "delete"}      -> remove an answer
import { put, list, get, del } from '@vercel/blob';

const ID = /^[a-z0-9-]{2,40}$/;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function readJson(pathname) {
  const r = await get(pathname, { access: 'private', useCache: false });
  if (!r || r.statusCode !== 200) return null;
  return JSON.parse(await new Response(r.stream).text());
}

function clean(obj) {
  const out = {};
  if (!obj || typeof obj !== 'object') return out;
  for (const [k, v] of Object.entries(obj).slice(0, 12)) {
    if (/^[a-z0-9]{1,20}$/i.test(k) && v != null) out[k] = String(v).slice(0, 600);
  }
  return out;
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Robots-Tag', 'noindex');
  const pin = String(req.headers['x-pin'] || '');
  if (!process.env.ADMIN_PIN || pin !== process.env.ADMIN_PIN) {
    await sleep(1200);
    return res.status(401).json({ error: 'Wrong PIN' });
  }

  try {
    if (req.method === 'GET') {
      const { blobs } = await list({ prefix: 'answers/', limit: 500 });
      const rows = await Promise.all(blobs.map((b) => readJson(b.pathname).catch(() => null)));
      return res.status(200).json({ answers: rows.filter(Boolean) });
    }

    if (req.method === 'POST') {
      const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : req.body || {};
      const id = String(body.id || '');
      if (!ID.test(id)) return res.status(400).json({ error: 'Bad id' });
      const path = `answers/${id}.json`;
      const prev = (await readJson(path).catch(() => null)) || {};
      const now = new Date().toISOString();
      let rec;
      if (body.action === 'delete') {
        await del(path).catch(() => {});
        return res.status(200).json({ ok: true, deleted: id });
      }
      if (body.action === 'applied') {
        if (!prev.id) return res.status(404).json({ error: 'No answer saved yet' });
        rec = { ...prev, status: 'applied', appliedAt: now, appliedBy: String(body.by || 'Claude').slice(0, 40), result: String(body.result || '').slice(0, 300) };
      } else {
        rec = {
          id,
          values: clean(body.values),
          note: String(body.note || '').slice(0, 800),
          status: 'saved',
          savedAt: now,
          history: [...(prev.history || []), ...(prev.savedAt ? [{ values: prev.values, note: prev.note, savedAt: prev.savedAt }] : [])].slice(-5),
        };
      }
      await put(path, JSON.stringify(rec), {
        access: 'private',
        allowOverwrite: true,
        addRandomSuffix: false,
        contentType: 'application/json',
      });
      return res.status(200).json({ ok: true, answer: rec });
    }

    res.setHeader('Allow', 'GET, POST');
    return res.status(405).json({ error: 'Method not allowed' });
  } catch (e) {
    return res.status(500).json({ error: 'Could not save. Try again.' });
  }
}
