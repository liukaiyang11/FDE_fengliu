/* 风柳骑士 · FDE_fengliu Unified Shell Script */
(function(){
  const SEARCH_INDEX = __SEARCH_INDEX__;
  const REPO = __REPO__;
  const rootPrefix = document.documentElement.getAttribute('data-root') || './';

  /* === Umami Custom Event Helper === */
  function trackEvent(name, data){
    try{
      if(window.umami && typeof window.umami.track === 'function'){
        window.umami.track(name, data || {});
      }
    }catch(e){}
  }

  const ICO_SUN = "<svg class=\"fl-ico\" width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"12\" r=\"4\"/><path d=\"M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41\"/></svg>";
  const ICO_MOON = "<svg class=\"fl-ico\" width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z\"/></svg>";
  const ICO_PIN = "<svg class=\"fl-ico\" width=\"12\" height=\"12\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><line x1=\"12\" y1=\"17\" x2=\"12\" y2=\"22\"/><path d=\"M5 17h14v-1.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V6h1a2 2 0 0 0 0-4H8a2 2 0 0 0 0 4h1v4.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24Z\"/></svg>";
  const ICO_COPY = "<svg class=\"fl-ico\" width=\"13\" height=\"13\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><rect x=\"9\" y=\"9\" width=\"13\" height=\"13\" rx=\"2\"/><path d=\"M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1\"/></svg>";
  const ICO_SPARK = "<svg class=\"fl-ico\" width=\"14\" height=\"14\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.85\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z\"/></svg>";
  const tBtn = document.getElementById('fl-theme-btn');
  function applyTheme(theme){
    if(theme === 'dark'){
      document.documentElement.setAttribute('data-theme','dark');
      if(tBtn){ tBtn.innerHTML=ICO_SUN; tBtn.title='切换亮色暖纸模式'; tBtn.setAttribute('aria-pressed','true'); }
    } else {
      document.documentElement.removeAttribute('data-theme');
      if(tBtn){ tBtn.innerHTML=ICO_MOON; tBtn.title='切换暗色护眼模式'; tBtn.setAttribute('aria-pressed','false'); }
    }
  }
  applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');
  if(tBtn){
    tBtn.onclick = () => {
      const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      try{ localStorage.setItem('fengliu-theme', next); }catch(e){}
      applyTheme(next);
    };
  }

  const mobBtn = document.getElementById('fl-mob-btn'), mobMenu = document.getElementById('fl-mob-menu');
  if(mobBtn && mobMenu){
    mobBtn.onclick = () => {
      const o = mobMenu.classList.toggle('open');
      mobBtn.setAttribute('aria-expanded', String(o));
      mobBtn.textContent = o ? '收起 ▴' : '篇目 ▾';
    };
  }
  /* Desktop dropdowns open on CSS :hover and click directly to the monograph overview */
  document.addEventListener('click', () => {
    document.querySelectorAll('.fl-dd.open').forEach(d => d.classList.remove('open'));
  });

  const starEl = document.getElementById('fl-gh-stars');
  if(starEl && location.protocol.startsWith('http')){
    const ck = 'fl-stars-' + REPO;
    try{
      const cached = JSON.parse(sessionStorage.getItem(ck) || 'null');
      if(cached && Date.now() - cached.t < 600000){ starEl.textContent = cached.v; }
      else {
        fetch('https://api.github.com/repos/' + REPO)
          .then(r => r.ok ? r.json() : null)
          .then(d => {
            if(d && typeof d.stargazers_count === 'number'){
              starEl.textContent = d.stargazers_count;
              try{ sessionStorage.setItem(ck, JSON.stringify({t:Date.now(), v:d.stargazers_count})); }catch(e){}
            }
          }).catch(()=>{});
      }
    }catch(e){}
  }

  const dlg = document.getElementById('fl-search-dlg');
  const openBtn = document.getElementById('fl-open-search');
  const closeBtn = document.getElementById('fl-s-close');
  const inp = document.getElementById('fl-s-input');
  const listEl = document.getElementById('fl-s-list');
  const cntEl = document.getElementById('fl-s-count');
  let selIdx = 0, curRows = [];

  function resolveHref(p){ return rootPrefix + p; }
  function escHtml(s){ return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

  function renderResults(q){
    const kw = (q || '').trim().toLowerCase();
    const parts = kw ? kw.split(/\s+/) : [];
    curRows = !parts.length
      ? SEARCH_INDEX.slice(0, 14)
      : SEARCH_INDEX.filter(it => {
          const hay = (it.tag + ' ' + it.title + ' ' + (it.sub || '')).toLowerCase();
          return parts.every(p => hay.includes(p));
        }).slice(0, 24);
    selIdx = 0;
    if(cntEl) cntEl.textContent = curRows.length + ' 条结果';
    if(!curRows.length){
      listEl.innerHTML = '<div class="fl-s-empty">未找到匹配条目，换个关键词试试（如 Ontology / MCP / 成熟度 / ROI）</div>';
      return;
    }
    listEl.innerHTML = curRows.map((it, idx) =>
      `<a class="fl-s-item ${idx===0?'sel':''}" href="${escHtml(resolveHref(it.url))}" data-i="${idx}">` +
      `<span class="fl-s-tag">${escHtml(it.tag)}</span>` +
      `<span><span class="fl-s-t">${escHtml(it.title)}</span>` +
      `${it.sub ? `<span class="fl-s-sub">${escHtml(it.sub)}</span>` : ''}</span></a>`
    ).join('');
  }

  function openSearch(){
    if(!dlg) return;
    if(!dlg.open){
      dlg.showModal();
      trackEvent('search_open', { page: location.pathname });
    }
    inp.value = '';
    renderResults('');
    setTimeout(() => inp.focus(), 10);
  }
  if(openBtn) openBtn.onclick = openSearch;
  if(closeBtn) closeBtn.onclick = () => dlg && dlg.close();
  if(dlg) dlg.addEventListener('click', e => { if(e.target === dlg) dlg.close(); });
  if(inp){
    inp.oninput = () => renderResults(inp.value);
    inp.onkeydown = e => {
      if(e.key === 'ArrowDown'){ e.preventDefault(); selIdx = Math.min(selIdx + 1, Math.max(0, curRows.length - 1)); }
      else if(e.key === 'ArrowUp'){ e.preventDefault(); selIdx = Math.max(selIdx - 1, 0); }
      else if(e.key === 'Enter' && curRows[selIdx]){ e.preventDefault(); location.href = resolveHref(curRows[selIdx].url); return; }
      else return;
      listEl.querySelectorAll('.fl-s-item').forEach((el, i) => {
        el.classList.toggle('sel', i === selIdx);
        if(i === selIdx) el.scrollIntoView({block:'nearest'});
      });
    };
  }
  document.addEventListener('keydown', e => {
    if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'){
      e.preventDefault();
      if(dlg && dlg.open) dlg.close(); else openSearch();
    }
  });

  if(location.protocol.startsWith('http') && document.getElementById('busuanzi_container_site_uv')){
    const s = document.createElement('script');
    s.async = true;
    s.src = 'https://busuanzi.ibruce.info/busuanzi/2.3/busuanzi.pure.mini.js';
    document.head.appendChild(s);
  }

  /* === Toast helper === */
  let toastEl = null, toastTimer = null;
  function showToast(msg){
    if(!toastEl){
      toastEl = document.createElement('div');
      toastEl.id = 'fl-toast';
      toastEl.setAttribute('role', 'status');
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2600);
  }
  async function copyText(txt, okMsg){
    try{
      await navigator.clipboard.writeText(txt);
      showToast(okMsg || '已复制到剪贴板');
    }catch(e){
      const ta = document.createElement('textarea');
      ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try{ document.execCommand('copy'); showToast(okMsg || '已复制到剪贴板'); }
      catch(_){ showToast('复制失败，请手动复制'); }
      ta.remove();
    }
  }

  /* === AI-Native Learning Panel === */
  const SITE_BASE = 'https://liukaiyang11.github.io/FDE_fengliu/';
  const pageTitle = (document.querySelector('h1') && document.querySelector('h1').textContent.trim()) || document.title;
  function currentMdUrl(){
    if(location.protocol.startsWith('http')){
      const u = new URL('article.md', location.href.endsWith('/') ? location.href : location.href + '/');
      return u.href;
    }
    return SITE_BASE + 'llms.txt';
  }
  function siteFileUrl(fn){
    if(location.protocol.startsWith('http')) return new URL(rootPrefix + fn, location.href).href;
    return SITE_BASE + fn;
  }
  function makeTutorPrompt(mode){
    const mdUrl = currentMdUrl();
    if(mode === 'socratic'){
      return `请先阅读我提供的 FDE 实战教材《${pageTitle}》（纯 Markdown 原文：${mdUrl} ）。\n\n请扮演资深 FDE（前线部署工程师）导师，不要一次性总结全文，而是用「苏格拉底式提问」分 5 轮考我：每轮提出一个来自真实企业现场的场景难题，等我作答后再点评我的盲区、给出工程级改进建议，并进入下一题。现在请出第 1 题。`;
    }
    if(mode === 'project'){
      return `请先阅读 FDE 实战教材《${pageTitle}》（纯 Markdown 原文：${mdUrl} ）。\n\n请作为 FDE 架构顾问，先向我询问 3 个关于我当前企业 AI 项目的背景问题（系统现状、核心痛点、交付约束），然后严格按照这篇教材的方法论，帮我输出一份可落地的现场诊断表与首期行动清单。`;
    }
    if(mode === 'interview'){
      return `请先阅读 FDE 实战教材《${pageTitle}》（纯 Markdown 原文：${mdUrl} ）。\n\n请扮演企业 CTO / 技术总监，围绕这篇教材的核心难点对我进行架构压力追问（包含边界条件、故障回滚、权限安全或成本算账）。每次只问 1 个尖锐问题，根据我的回答继续深挖，最后给我打分并指出遗漏点。`;
    }
    return `请阅读 FDE 实战教材《${pageTitle}》（${mdUrl} ），作为资深 FDE 导师带我系统掌握本篇核心工程方法论，并先用 3 个直击现场痛点的问题检验我的理解。`;
  }

  const aiDd = document.getElementById('fl-ai-dd');
  const aiBtn = document.getElementById('fl-ai-btn');
  if(aiBtn && aiDd){
    aiBtn.addEventListener('click', e => {
      e.stopPropagation();
      const open = aiDd.classList.toggle('open');
      aiBtn.setAttribute('aria-expanded', String(open));
      if(open) trackEvent('ai_companion_open', { page: location.pathname });
    });
    document.addEventListener('click', e => {
      if(!aiDd.contains(e.target)){
        aiDd.classList.remove('open');
        aiBtn.setAttribute('aria-expanded', 'false');
      }
    });
    aiDd.addEventListener('click', async e => {
      const el = e.target.closest('[data-ai-act]');
      if(!el) return;
      const act = el.getAttribute('data-ai-act');
      trackEvent('ai_prompt_copy', { action: act, page: location.pathname });
      if(act === 'open-chatgpt'){
        el.href = 'https://chatgpt.com/?q=' + encodeURIComponent(makeTutorPrompt('socratic'));
        return;
      }
      if(act === 'open-claude'){
        el.href = 'https://claude.ai/new?q=' + encodeURIComponent(makeTutorPrompt('socratic'));
        return;
      }
      e.preventDefault();
      if(act === 'copy-md'){
        try{
          const r = await fetch('./article.md');
          if(!r.ok) throw new Error('HTTP ' + r.status);
          const md = await r.text();
          await copyText(md, '已复制本篇完整 Markdown（' + md.length + ' 字）');
        }catch(_){
          const mainEl = document.querySelector('main') || document.querySelector('article') || document.body;
          await copyText(mainEl.innerText, '已复制本篇纯文本内容');
        }
      }else if(act === 'copy-md-url'){
        await copyText(currentMdUrl(), '已复制本篇 .md 直链');
      }else if(act === 'copy-codex'){
        const cmd = `请读取这篇 FDE 实战教材（${currentMdUrl()}），并参考开源仓库 https://github.com/${REPO} 中对应卷的 field/、toolkit/、lab/ 实战模板，帮我拆解本篇的工程落地步骤，并用我的实际业务场景带我演练一遍。`;
        await copyText(cmd, '已复制 Codex / Claude Code 学习指令');
      }else if(act === 'prompt-socratic'){
        await copyText(makeTutorPrompt('socratic'), '已复制「苏格拉底考我」伴学提示词');
      }else if(act === 'prompt-project'){
        await copyText(makeTutorPrompt('project'), '已复制「套用到我项目」诊断提示词');
      }else if(act === 'prompt-interview'){
        await copyText(makeTutorPrompt('interview'), '已复制「架构追问」演练提示词');
      }else if(act === 'copy-llms-url'){
        await copyText(siteFileUrl('llms.txt'), '已复制全站 llms.txt 索引直链');
      }else if(act === 'copy-llms-full-url'){
        await copyText(siteFileUrl('llms-full.txt'), '已复制全站 llms-full.txt 合集直链');
      }else if(act === 'copy-codex-site'){
        const cmd = `请读取《FDE 企业级 AI 交付实战》全系列索引（${siteFileUrl('llms.txt')}），仓库地址 https://github.com/${REPO} 。请先根据我的背景帮我定制一份八卷学习路径，再从最贴合我工作的一卷开始带我实战演练。`;
        await copyText(cmd, '已复制 Codex / Claude Code 全库伴学指令');
      }
      aiDd.classList.remove('open');
      aiBtn.setAttribute('aria-expanded', 'false');
    });
  }

  /* === Umami Outbound & Interactive Tool Telemetry (deduplicated) === */
  const trackedTools = new WeakSet();
  const TOOL_SEL = '.tool, .lab, .calc, #sim, #timeout, #lab, #gpu-calc, #eval-lab, #calculator, form[id], .g-filter';
  function onToolInteract(e){
    const box = e.target && e.target.closest ? e.target.closest(TOOL_SEL) : null;
    if(!box || trackedTools.has(box)) return;
    trackedTools.add(box);
    trackEvent('interactive_tool_use', {
      tool: box.id || (box.className && String(box.className).split(/\s+/)[0]) || 'tool',
      page: location.pathname,
    });
  }
  document.addEventListener('input', onToolInteract, true);
  document.addEventListener('change', onToolInteract, true);
  document.addEventListener('click', e => {
    const a = e.target && e.target.closest ? e.target.closest('a[href^="http"]') : null;
    if(a){
      try{
        const u = new URL(a.href);
        if(u.host && u.host !== location.host){
          trackEvent('outbound_click', { host: u.host, page: location.pathname });
        }
      }catch(_){}
    }
    const btn = e.target && e.target.closest ? e.target.closest('button') : null;
    if(btn) onToolInteract(e);
  }, true);

  /* === 3-Level Slide-Out TOC Drawer + H2 Section Copy === */
  const tocOpenBtn = document.getElementById('fl-toc-open');
  const articleRoot = document.querySelector('main article') || document.querySelector('main') || document.querySelector('article');
  if(tocOpenBtn && articleRoot){
    document.body.classList.add('fl-has-toc');
    const rawHeads = [...articleRoot.querySelectorAll('h2, h3, h4')].filter(h =>
      !h.closest('.hero, .tool, .lab, .calc, .next-card, .next-part, .callout, .decision, .card, .note, .after, blockquote, #sim, #timeout, #lab, #gpu-calc, #eval-lab, #calculator, .fl-footer, aside')
    );

    // Ensure unique IDs & build 3-level tree: ch(h2) -> sec(h3) -> sub(h4)
    const tree = [];
    let curCh = null, curSec = null, autoId = 0, c2 = 0, c3 = 0, c4 = 0;
    const allNodes = [];

    rawHeads.forEach(h => {
      const tag = h.tagName.toLowerCase();
      if(!h.id){ autoId++; h.id = 'fl-sec-' + autoId; }
      const text = h.textContent.replace(/\s+/g, ' ').trim();
      if(!text) return;
      if(tag === 'h2'){
        c2++;
        curCh = { id: h.id, text, level: 2, num: String(c2).padStart(2,'0'), el: h, kids: [] };
        curSec = null;
        tree.push(curCh);
        allNodes.push(curCh);
      }else if(tag === 'h3'){
        c3++;
        const node = { id: h.id, text, level: 3, el: h, kids: [] };
        if(!curCh){ curCh = { id: h.id, text, level: 2, num: '01', el: h, kids: [] }; tree.push(curCh); allNodes.push(curCh); }
        else{ curCh.kids.push(node); allNodes.push(node); }
        curSec = node;
      }else if(tag === 'h4'){
        c4++;
        const node = { id: h.id, text, level: 4, el: h, kids: [] };
        if(curSec){ curSec.kids.push(node); allNodes.push(node); }
        else if(curCh){ curCh.kids.push(node); allNodes.push(node); }
      }
    });

    // Add subtle hover copy/ask actions to each H2
    tree.forEach((ch, idx) => {
      const nextH2 = tree[idx + 1] ? tree[idx + 1].el : null;
      const bar = document.createElement('span');
      bar.className = 'fl-sec-act';
      bar.innerHTML = `<button type="button" data-sa="copy">${ICO_COPY} 本节</button><button type="button" data-sa="ask">${ICO_SPARK} 问 AI</button>`;
      bar.addEventListener('click', e => {
        const b = e.target.closest('button[data-sa]');
        if(!b) return;
        e.preventDefault(); e.stopPropagation();
        let buf = [ch.text];
        let sib = ch.el.nextElementSibling;
        while(sib && sib !== nextH2){
          if(!sib.matches('script,style')){
            const t = sib.innerText && sib.innerText.trim();
            if(t) buf.push(t);
          }
          sib = sib.nextElementSibling;
        }
        const secText = buf.join('\n\n');
        if(b.getAttribute('data-sa') === 'copy'){
          copyText(secText, '已复制本节纯文本（' + secText.length + ' 字）');
        }else{
          const p = `以下是《${pageTitle}》中的一节内容（${ch.text}），请作为资深 FDE 导师帮我提炼核心工程要点，并给我出 2 道结合企业现场的追问题检验理解：\n\n` + secText;
          copyText(p, '已复制「本节 + 问 AI 提示词」，直接粘贴给任意 AI');
        }
      });
      ch.el.appendChild(bar);
    });

    // Migrate legacy quick tool links from hidden <aside>
    const quickLinks = [...document.querySelectorAll('aside .quick a')].map(a =>
      `<a href="${escHtml(a.getAttribute('href') || '#')}">${escHtml(a.textContent.trim())}</a>`
    );

    // Build Drawer DOM
    const backdrop = document.createElement('div');
    backdrop.id = 'fl-toc-backdrop';
    const tabBtn = document.createElement('button');
    tabBtn.id = 'fl-toc-tab';
    tabBtn.type = 'button';
    tabBtn.textContent = '☰ 章节目录';
    tabBtn.title = '展开三级章节目录（快捷键 [ ）';

    const drawer = document.createElement('aside');
    drawer.id = 'fl-toc-drawer';
    drawer.setAttribute('aria-label', '三级章节目录');

    function renderTreeHtml(){
      return tree.map((ch, ci) => {
        const hasKids = ch.kids.length > 0;
        const kidsHtml = hasKids ? `<div class="fl-t-kids">${ch.kids.map(sec => {
          const hasSub = sec.kids && sec.kids.length > 0;
          const subHtml = hasSub ? `<div class="fl-t-kids">${sec.kids.map(sub =>
            `<div class="fl-t-row" data-id="${escHtml(sub.id)}"><span class="fl-t-tog empty">·</span><a class="fl-t-a l4" href="#${escHtml(sub.id)}">${escHtml(sub.text)}</a></div>`
          ).join('')}</div>` : '';
          return `<div class="fl-t-sec open" data-sec="${escHtml(sec.id)}"><div class="fl-t-row" data-id="${escHtml(sec.id)}"><button type="button" class="fl-t-tog ${hasSub?'':'empty'}" aria-label="展开/折叠">${hasSub?'▾':''}</button><a class="fl-t-a l3" href="#${escHtml(sec.id)}">${escHtml(sec.text)}</a></div>${subHtml}</div>`;
        }).join('')}</div>` : '';
        return `<div class="fl-t-ch ${ci===0?'open':''}" data-ch="${escHtml(ch.id)}"><div class="fl-t-row" data-id="${escHtml(ch.id)}"><button type="button" class="fl-t-tog ${hasKids?'':'empty'}" aria-label="展开/折叠">${hasKids?(ci===0?'▾':'▸'):''}</button><a class="fl-t-a l2" href="#${escHtml(ch.id)}"><span class="fl-t-num">${ch.num}</span>${escHtml(ch.text)}</a></div>${kidsHtml}</div>`;
      }).join('');
    }

    const statsText = `共 ${c2} 章` + (c3 ? ` · ${c3} 节` : '') + (c4 ? ` · ${c4} 小节` : '');
    drawer.innerHTML =
      `<div class="fl-td-head"><strong>章节大纲 · 三级目录</strong><div class="fl-td-acts"><button type="button" class="fl-td-pin" id="fl-td-pin" title="大屏固定侧栏">${ICO_PIN} 固定</button><button type="button" id="fl-td-close">收起 ✕</button></div></div>` +
      `<div class="fl-td-search"><input type="search" id="fl-td-filter" placeholder="筛选章节关键词…" aria-label="筛选章节"></div>` +
      `<div class="fl-td-meta"><span>${statsText}</span><button type="button" id="fl-td-expall">全部展开</button></div>` +
      `<div class="fl-td-tree" id="fl-td-tree">${renderTreeHtml()}</div>` +
      `<div class="fl-td-foot"><div class="fl-td-foot-title">本章实战与伴学</div><div class="fl-td-tools">${quickLinks.join('')}<button type="button" class="fl-td-ai" id="fl-td-copymd">${ICO_COPY} 复制本章 MD</button></div></div>`;

    document.body.appendChild(backdrop);
    document.body.appendChild(tabBtn);
    document.body.appendChild(drawer);

    const pinBtn = document.getElementById('fl-td-pin');
    const closeTocBtn = document.getElementById('fl-td-close');
    const filterInp = document.getElementById('fl-td-filter');
    const expAllBtn = document.getElementById('fl-td-expall');
    const treeWrap = document.getElementById('fl-td-tree');
    const copyMdFoot = document.getElementById('fl-td-copymd');

    function setOpen(open){
      document.body.classList.toggle('fl-toc-open', open);
      tocOpenBtn.setAttribute('aria-expanded', String(open || document.body.classList.contains('fl-toc-pinned')));
    }
    function setPin(pin){
      const canPin = window.innerWidth >= 1280;
      const on = pin && canPin;
      document.body.classList.toggle('fl-toc-pinned', on);
      if(on) document.body.classList.remove('fl-toc-open');
      if(pinBtn){ pinBtn.classList.toggle('on', on); pinBtn.innerHTML = ICO_PIN + (on ? ' 已固定' : ' 固定'); }
      tocOpenBtn.setAttribute('aria-expanded', String(on || document.body.classList.contains('fl-toc-open')));
      try{ localStorage.setItem('fl_toc_pin', on ? '1' : '0'); }catch(e){}
    }

    // Default to pinned on wide screens (>= 1280px) unless user explicitly closed it
    try{
      const savedPin = localStorage.getItem('fl_toc_pin');
      if(savedPin !== '0' && window.innerWidth >= 1280) setPin(true);
    }catch(e){
      if(window.innerWidth >= 1280) setPin(true);
    }

    tocOpenBtn.onclick = () => {
      if(document.body.classList.contains('fl-toc-pinned')){ setPin(false); setOpen(false); }
      else setOpen(!document.body.classList.contains('fl-toc-open'));
    };
    tabBtn.onclick = () => setOpen(true);
    backdrop.onclick = () => setOpen(false);
    closeTocBtn.onclick = () => { setPin(false); setOpen(false); };
    if(pinBtn) pinBtn.onclick = () => setPin(!document.body.classList.contains('fl-toc-pinned'));
    if(copyMdFoot) copyMdFoot.onclick = () => {
      const btn = document.querySelector('[data-ai-act="copy-md"]');
      if(btn) btn.click();
    };

    // Toggle individual chapters/sections
    treeWrap.addEventListener('click', e => {
      const tog = e.target.closest('.fl-t-tog');
      if(tog && !tog.classList.contains('empty')){
        const box = tog.closest('.fl-t-sec, .fl-t-ch');
        if(box){
          const isOpen = box.classList.toggle('open');
          tog.textContent = isOpen ? '▾' : '▸';
        }
        return;
      }
      const link = e.target.closest('a.fl-t-a');
      if(link && !document.body.classList.contains('fl-toc-pinned')){
        setOpen(false);
      }
    });

    // Expand / Collapse all
    let allExp = false;
    expAllBtn.onclick = () => {
      allExp = !allExp;
      treeWrap.querySelectorAll('.fl-t-ch, .fl-t-sec').forEach(box => {
        box.classList.toggle('open', allExp);
        const t = box.querySelector(':scope > .fl-t-row > .fl-t-tog');
        if(t && !t.classList.contains('empty')) t.textContent = allExp ? '▾' : '▸';
      });
      expAllBtn.textContent = allExp ? '全部折叠' : '全部展开';
    };

    // Filter headings inside TOC
    filterInp.oninput = () => {
      const q = filterInp.value.trim().toLowerCase();
      if(!q){
        treeWrap.querySelectorAll('.fl-t-ch, .fl-t-sec, .fl-t-row').forEach(el => el.style.display = '');
        return;
      }
      treeWrap.querySelectorAll('.fl-t-ch').forEach(ch => {
        let chMatch = false;
        ch.querySelectorAll('.fl-t-row').forEach(row => {
          const hit = row.textContent.toLowerCase().includes(q);
          row.style.display = hit ? '' : 'none';
          if(hit) chMatch = true;
        });
        ch.style.display = chMatch ? '' : 'none';
        if(chMatch){
          ch.classList.add('open');
          ch.querySelectorAll('.fl-t-sec').forEach(s => s.classList.add('open'));
        }
      });
    };

    // Scroll spy: highlight active heading & auto-expand its chapter
    const rowById = new Map();
    treeWrap.querySelectorAll('.fl-t-row[data-id]').forEach(r => rowById.set(r.getAttribute('data-id'), r));
    let activeId = null;
    function setActive(id){
      if(!id || id === activeId) return;
      activeId = id;
      treeWrap.querySelectorAll('.fl-t-row.act').forEach(r => r.classList.remove('act'));
      const row = rowById.get(id);
      if(!row) return;
      row.classList.add('act');
      const ch = row.closest('.fl-t-ch');
      if(ch && !ch.classList.contains('open')){
        ch.classList.add('open');
        const t = ch.querySelector(':scope > .fl-t-row > .fl-t-tog');
        if(t && !t.classList.contains('empty')) t.textContent = '▾';
      }
      const sec = row.closest('.fl-t-sec');
      if(sec && !sec.classList.contains('open')){
        sec.classList.add('open');
        const t = sec.querySelector(':scope > .fl-t-row > .fl-t-tog');
        if(t && !t.classList.contains('empty')) t.textContent = '▾';
      }
      row.scrollIntoView({ block: 'nearest' });
    }
    if('IntersectionObserver' in window && allNodes.length){
      const io = new IntersectionObserver(entries => {
        const vis = entries.filter(e => e.isIntersecting).sort((a,b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if(vis.length) setActive(vis[0].target.id);
      }, { rootMargin: '-72px 0px -70% 0px', threshold: 0 });
      allNodes.forEach(n => io.observe(n.el));
    }

    // Keyboard shortcuts: '[' toggles drawer, 'Esc' closes drawer, 'w' cycles reading width
    const widthSw = document.getElementById('fl-width-sw');
    const W_ORDER = ['std', 'wide', 'full'];
    const W_LABEL = { std: '标准（940px）', wide: '宽幅（1180px）', full: '全宽（1420px）' };
    function applyWidth(mode, notify){
      if(!W_ORDER.includes(mode)) mode = 'std';
      if(mode === 'std') document.documentElement.removeAttribute('data-width');
      else document.documentElement.setAttribute('data-width', mode);
      if(widthSw) widthSw.querySelectorAll('button[data-w]').forEach(b => b.classList.toggle('on', b.getAttribute('data-w') === mode));
      try{ localStorage.setItem('fl_width_mode', mode); }catch(e){}
      if(notify) showToast('版宽已切换：' + W_LABEL[mode]);
    }
    try{ applyWidth(localStorage.getItem('fl_width_mode') || 'std', false); }catch(e){}
    if(widthSw){
      widthSw.addEventListener('click', e => {
        const b = e.target.closest('button[data-w]');
        if(b) applyWidth(b.getAttribute('data-w'), true);
      });
    }

    // Subtle pointer ambient glow on wide screens (>= 1440px)
    if(window.matchMedia && window.matchMedia('(min-width: 1440px)').matches && !window.matchMedia('(prefers-reduced-motion: reduce)').matches){
      let raf = 0, px = 0, py = 0;
      document.addEventListener('mousemove', e => {
        px = e.clientX; py = e.clientY;
        if(!raf){
          raf = requestAnimationFrame(() => {
            document.documentElement.style.setProperty('--mx', px + 'px');
            document.documentElement.style.setProperty('--my', py + 'px');
            raf = 0;
          });
        }
      }, { passive: true });
    }

    // Scroll Reveal motion for figures, quotes, code boxes, and interactive labs
    if('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches){
      const revEls = [...articleRoot.querySelectorAll('figure, blockquote, .code-box, .tool, section.lab, section.calc, #timeout, #sim, #lab, #gpu-calc, #eval-lab, #calculator')];
      const vh = window.innerHeight || 900;
      const revIO = new IntersectionObserver(entries => {
        entries.forEach(en => {
          if(en.isIntersecting){ en.target.classList.add('in'); revIO.unobserve(en.target); }
        });
      }, { rootMargin: '0px 0px -40px 0px', threshold: 0.04 });
      revEls.forEach(el => {
        const r = el.getBoundingClientRect();
        if(r.top < vh * 0.92){ el.classList.add('in'); }
        else { el.classList.add('fl-rev'); revIO.observe(el); }
      });
    }

    document.addEventListener('keydown', e => {
      if(e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
      if(e.key === '[' && !e.metaKey && !e.ctrlKey && !e.altKey){
        e.preventDefault();
        tocOpenBtn.click();
      }else if((e.key === 'w' || e.key === 'W') && !e.metaKey && !e.ctrlKey && !e.altKey && widthSw){
        e.preventDefault();
        const cur = document.documentElement.getAttribute('data-width') || 'std';
        const next = W_ORDER[(W_ORDER.indexOf(cur) + 1) % W_ORDER.length];
        applyWidth(next, true);
      }else if(e.key === 'Escape' && document.body.classList.contains('fl-toc-open')){
        setOpen(false);
      }
    });
  }

  /* === Minimal Editorial Like & Errata Feedback Bar (Cloudflare Function + Supabase) === */
  (function initEngageBar(){
    if(!location.protocol.startsWith('http')) return;
    const pager = document.querySelector('.fl-pager');
    const mountHost = pager ? pager.parentNode : (document.querySelector('main article') || document.querySelector('main'));
    if(!mountHost || (!pager && !document.body.classList.contains('fl-has-toc'))) return;

    const API_URL = location.hostname.endsWith('.pages.dev')
      ? '/api/engage'
      : 'https://fde-fengliu.pages.dev/api/engage';

    let slug = location.pathname.replace(/^\/FDE_fengliu\b/i, '').replace(/\/index\.html$/i, '/');
    if(!slug.startsWith('/')) slug = '/' + slug;
    if(!slug.endsWith('/') && !slug.endsWith('.html')) slug += '/';

    const storeKey = 'fl-liked:' + slug;
    let likedLocal = false;
    try{ likedLocal = localStorage.getItem(storeKey) === '1'; }catch(_){}

    const box = document.createElement('section');
    box.className = 'fl-engage';
    box.setAttribute('aria-label', '读者点赞与勘误反馈');
    box.innerHTML =
      '<div class="fl-eng-bar">' +
        '<div class="fl-eng-left">' +
          '<span class="fl-eng-q">觉得这篇内容对现场交付有帮助？</span>' +
          '<button type="button" class="fl-like-btn' + (likedLocal ? ' liked' : '') + '" id="fl-like-btn" aria-pressed="' + String(likedLocal) + '">' +
            '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/></svg>' +
            '<span id="fl-like-lbl">' + (likedLocal ? '已赞' : '有用') + '</span>' +
            '<span class="fl-like-cnt" id="fl-like-cnt">—</span>' +
          '</button>' +
        '</div>' +
        '<button type="button" class="fl-fb-toggle" id="fl-fb-toggle" aria-expanded="false">发现勘误或有建议 ▾</button>' +
      '</div>' +
      '<form class="fl-fb-form" id="fl-fb-form" novalidate>' +
        '<div class="fl-fb-kinds">' +
          '<label><input type="radio" name="kind" value="errata" checked>勘误纠错</label>' +
          '<label><input type="radio" name="kind" value="suggestion">补充建议</label>' +
          '<label><input type="radio" name="kind" value="praise">实战共鸣</label>' +
        '</div>' +
        '<textarea id="fl-fb-text" maxlength="1000" placeholder="欢迎指出错别字、公式/图解细节或你在企业现场遇到的真实案例（2–1000 字）…"></textarea>' +
        '<input type="text" class="fl-hp" id="fl-fb-hp" tabindex="-1" autocomplete="off" aria-hidden="true">' +
        '<div class="fl-fb-foot">' +
          '<input type="text" id="fl-fb-contact" maxlength="120" placeholder="可选：称呼或联系方式（如 GitHub / 邮箱，仅作者可见）">' +
          '<button type="submit" class="fl-fb-submit" id="fl-fb-submit">提交给作者</button>' +
        '</div>' +
        '<p class="fl-fb-msg" id="fl-fb-msg" role="status"></p>' +
      '</form>';

    if(pager) pager.parentNode.insertBefore(box, pager);
    else mountHost.appendChild(box);

    const likeBtn = box.querySelector('#fl-like-btn');
    const likeLbl = box.querySelector('#fl-like-lbl');
    const likeCnt = box.querySelector('#fl-like-cnt');
    const fbToggle = box.querySelector('#fl-fb-toggle');
    const fbForm = box.querySelector('#fl-fb-form');
    const fbText = box.querySelector('#fl-fb-text');
    const fbContact = box.querySelector('#fl-fb-contact');
    const fbHp = box.querySelector('#fl-fb-hp');
    const fbSubmit = box.querySelector('#fl-fb-submit');
    const fbMsg = box.querySelector('#fl-fb-msg');

    function setLikeUi(likes, liked){
      if(typeof likes === 'number' && !Number.isNaN(likes)) likeCnt.textContent = String(likes);
      if(liked){
        likeBtn.classList.add('liked');
        likeBtn.setAttribute('aria-pressed', 'true');
        likeLbl.textContent = '已赞';
        try{ localStorage.setItem(storeKey, '1'); }catch(_){}
      }
    }

    // Fetch current like count silently (never throw on offline/blocked)
    fetch(API_URL + '?slug=' + encodeURIComponent(slug))
      .then(r => r.ok ? r.json() : null)
      .then(d => {
        if(d && d.configured !== false) setLikeUi(d.likes, d.liked || likedLocal);
      })
      .catch(() => {});

    likeBtn.addEventListener('click', async () => {
      if(likeBtn.classList.contains('liked')){
        showToast('你已经赞过这篇啦，感谢支持');
        return;
      }
      const curNum = parseInt(likeCnt.textContent, 10);
      setLikeUi(Number.isNaN(curNum) ? 1 : curNum + 1, true);
      trackEvent('article_like', { page: slug });
      try{
        const r = await fetch(API_URL, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ action: 'like', slug }),
        });
        const d = r.ok ? await r.json() : null;
        if(d && typeof d.likes === 'number') setLikeUi(d.likes, true);
        showToast('感谢点赞，已记录');
      }catch(_){
        showToast('本地已记录点赞（后端同步待连通）');
      }
    });

    fbToggle.addEventListener('click', () => {
      const open = fbForm.classList.toggle('open');
      fbToggle.setAttribute('aria-expanded', String(open));
      fbToggle.textContent = open ? '收起反馈表单 ▴' : '发现勘误或有建议 ▾';
      if(open) fbText.focus();
    });

    fbForm.addEventListener('submit', async e => {
      e.preventDefault();
      const content = (fbText.value || '').trim();
      if(content.length < 2){
        fbMsg.textContent = '请至少输入 2 个字的反馈内容。';
        return;
      }
      const kindEl = fbForm.querySelector('input[name="kind"]:checked');
      const kind = kindEl ? kindEl.value : 'errata';
      fbSubmit.disabled = true;
      fbMsg.textContent = '正在提交…';
      try{
        const r = await fetch(API_URL, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            action: 'feedback',
            slug,
            kind,
            content,
            contact: (fbContact.value || '').trim(),
            website: (fbHp.value || '').trim(),
          }),
        });
        const d = await r.json().catch(() => ({}));
        if(r.ok && d.ok){
          fbText.value = '';
          fbMsg.textContent = '提交成功！非常感谢你的勘误与建议。';
          trackEvent('feedback_submit', { kind, page: slug });
          showToast('反馈已收到，感谢贡献');
        }else{
          fbMsg.textContent = d.error || '提交暂不可用，请稍后重试或前往 GitHub Issue 留言。';
        }
      }catch(_){
        fbMsg.textContent = '网络连接失败，请稍后重试。';
      }finally{
        fbSubmit.disabled = false;
      }
    });
  })();
})();
