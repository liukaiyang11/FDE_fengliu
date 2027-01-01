/**
 * Cloudflare Pages Function: /api/engage
 * Handles privacy-friendly page likes & reader errata/feedback backed by Supabase Postgres.
 * Shared across Cloudflare Pages (fde-fengliu.pages.dev) and GitHub Pages (liukaiyang11.github.io/FDE_fengliu).
 */

const ALLOWED_ORIGINS = new Set([
  'https://fde-fengliu.pages.dev',
  'https://liukaiyang11.github.io',
]);

function corsHeaders(request) {
  const origin = request.headers.get('Origin') || '';
  const allowOrigin =
    ALLOWED_ORIGINS.has(origin) ||
    /^https:\/\/[a-z0-9-]+\.fde-fengliu\.pages\.dev$/.test(origin) ||
    /^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(origin)
      ? origin
      : 'https://fde-fengliu.pages.dev';
  return {
    'Access-Control-Allow-Origin': allowOrigin,
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Vary': 'Origin',
  };
}

function jsonResp(data, status, request) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      ...corsHeaders(request),
    },
  });
}

function normalizeSlug(raw) {
  let s = String(raw || '').trim();
  s = s.replace(/^\/FDE_fengliu\b/i, '');
  if (!s.startsWith('/')) s = '/' + s;
  s = s.replace(/\/index\.html$/i, '/');
  if (!s.endsWith('/') && !s.endsWith('.html')) s += '/';
  if (s.length > 160 || !/^\/[a-zA-Z0-9\-_/.]*$/.test(s)) return null;
  return s;
}

async function sha256Hex(str) {
  const buf = new TextEncoder().encode(str);
  const digest = await crypto.subtle.digest('SHA-256', buf);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, '0'))
    .join('');
}

async function getIpHash(request, env) {
  const ip =
    request.headers.get('CF-Connecting-IP') ||
    request.headers.get('X-Forwarded-For') ||
    'unknown';
  const salt = env.IP_SALT || 'fde-fengliu-default-salt';
  return sha256Hex(`${ip}::${salt}`);
}

function sbHeaders(env, extra = {}) {
  return {
    apikey: env.SUPABASE_SERVICE_ROLE_KEY,
    Authorization: `Bearer ${env.SUPABASE_SERVICE_ROLE_KEY}`,
    'Content-Type': 'application/json',
    ...extra,
  };
}

async function sbFetch(env, path, options = {}) {
  const base = (env.SUPABASE_URL || '').replace(/\/+$/, '');
  return fetch(`${base}/rest/v1/${path}`, {
    ...options,
    headers: sbHeaders(env, options.headers || {}),
  });
}

async function getLikeCount(env, slug) {
  const res = await sbFetch(
    env,
    `page_likes?slug=eq.${encodeURIComponent(slug)}&select=likes`
  );
  if (!res.ok) return 0;
  const rows = await res.json();
  return Array.isArray(rows) && rows[0] ? Number(rows[0].likes || 0) : 0;
}

async function hasLiked(env, slug, ipHash) {
  const res = await sbFetch(
    env,
    `page_like_events?slug=eq.${encodeURIComponent(slug)}&ip_hash=eq.${encodeURIComponent(ipHash)}&select=slug`
  );
  if (!res.ok) return false;
  const rows = await res.json();
  return Array.isArray(rows) && rows.length > 0;
}

export async function onRequestOptions({ request }) {
  return new Response(null, { status: 204, headers: corsHeaders(request) });
}

export async function onRequestGet({ request, env }) {
  if (!env.SUPABASE_URL || !env.SUPABASE_SERVICE_ROLE_KEY) {
    return jsonResp({ configured: false, likes: 0, liked: false }, 200, request);
  }
  const url = new URL(request.url);
  const slug = normalizeSlug(url.searchParams.get('slug') || '/');
  if (!slug) return jsonResp({ error: 'Invalid slug' }, 400, request);

  try {
    const ipHash = await getIpHash(request, env);
    const [likes, liked] = await Promise.all([
      getLikeCount(env, slug),
      hasLiked(env, slug, ipHash),
    ]);
    return jsonResp({ configured: true, slug, likes, liked }, 200, request);
  } catch (err) {
    return jsonResp({ error: 'Upstream unavailable' }, 502, request);
  }
}

export async function onRequestPost({ request, env }) {
  if (!env.SUPABASE_URL || !env.SUPABASE_SERVICE_ROLE_KEY) {
    return jsonResp({ error: 'Backend not configured yet' }, 503, request);
  }

  let body;
  try {
    body = await request.json();
  } catch (_) {
    return jsonResp({ error: 'Invalid JSON' }, 400, request);
  }

  const action = String(body?.action || '');
  const slug = normalizeSlug(body?.slug || '');
  if (!slug) return jsonResp({ error: 'Invalid slug' }, 400, request);

  const ipHash = await getIpHash(request, env);

  if (action === 'like') {
    try {
      // Idempotent insert into page_like_events (PK: slug + ip_hash)
      const evRes = await sbFetch(env, 'page_like_events', {
        method: 'POST',
        headers: { Prefer: 'return=minimal,resolution=ignore-duplicates' },
        body: JSON.stringify({ slug, ip_hash: ipHash }),
      });

      // Check if this IP had already liked via status or fallback check
      const currentLikes = await getLikeCount(env, slug);
      if (evRes.status === 201) {
        const nextLikes = currentLikes + 1;
        await sbFetch(env, 'page_likes', {
          method: 'POST',
          headers: { Prefer: 'resolution=merge-duplicates,return=minimal' },
          body: JSON.stringify({
            slug,
            likes: nextLikes,
            updated_at: new Date().toISOString(),
          }),
        });
        return jsonResp({ slug, likes: nextLikes, liked: true }, 200, request);
      }
      return jsonResp({ slug, likes: currentLikes, liked: true }, 200, request);
    } catch (_) {
      return jsonResp({ error: 'Like failed' }, 502, request);
    }
  }

  if (action === 'feedback') {
    // Honeypot anti-bot check: silently accept and drop
    if (String(body?.website || '').trim()) {
      return jsonResp({ ok: true }, 200, request);
    }
    const kind = String(body?.kind || 'errata');
    if (!['errata', 'suggestion', 'praise'].includes(kind)) {
      return jsonResp({ error: 'Invalid feedback kind' }, 400, request);
    }
    const content = String(body?.content || '').trim();
    if (content.length < 2 || content.length > 1000) {
      return jsonResp({ error: '内容长度需在 2 至 1000 字之间' }, 400, request);
    }
    const contact = String(body?.contact || '').trim().slice(0, 120);

    try {
      // 60-second per-IP rate limit
      const sinceIso = new Date(Date.now() - 60_000).toISOString();
      const recentRes = await sbFetch(
        env,
        `page_feedback?ip_hash=eq.${encodeURIComponent(ipHash)}&created_at=gte.${encodeURIComponent(sinceIso)}&select=id&limit=1`
      );
      if (recentRes.ok) {
        const recent = await recentRes.json();
        if (Array.isArray(recent) && recent.length > 0) {
          return jsonResp({ error: '提交太频繁，请 1 分钟后再试' }, 429, request);
        }
      }

      const insRes = await sbFetch(env, 'page_feedback', {
        method: 'POST',
        headers: { Prefer: 'return=minimal' },
        body: JSON.stringify({ slug, kind, content, contact, ip_hash: ipHash }),
      });
      if (!insRes.ok) {
        return jsonResp({ error: '保存失败，请稍后重试' }, 502, request);
      }
      return jsonResp({ ok: true }, 200, request);
    } catch (_) {
      return jsonResp({ error: 'Feedback failed' }, 502, request);
    }
  }

  return jsonResp({ error: 'Unsupported action' }, 400, request);
}
