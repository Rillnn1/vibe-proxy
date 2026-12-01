ADMIN_HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="robots" content="noindex,nofollow">
<title>Vibe Proxy · Console</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' shape-rendering='crispEdges'%3E%3Crect width='16' height='16' rx='3' fill='%2317140F'/%3E%3Crect x='3' y='3' width='2' height='2' fill='%23FFD800'/%3E%3Crect x='11' y='3' width='2' height='2' fill='%23FFD800'/%3E%3Crect x='3' y='5' width='2' height='2' fill='%23FFAF00'/%3E%3Crect x='11' y='5' width='2' height='2' fill='%23FFAF00'/%3E%3Crect x='5' y='7' width='2' height='2' fill='%23FF8205'/%3E%3Crect x='9' y='7' width='2' height='2' fill='%23FF8205'/%3E%3Crect x='5' y='9' width='2' height='2' fill='%23FA500F'/%3E%3Crect x='9' y='9' width='2' height='2' fill='%23FA500F'/%3E%3Crect x='7' y='11' width='2' height='2' fill='%23E10500'/%3E%3C/svg%3E">
<style>
  :root {
    --bg: #f6f5f2;
    --bg-elev: #ffffff;
    --surface-2: #f1efea;
    --surface-3: #e9e6df;
    --border: #e6e2da;
    --border-strong: #d3cec4;
    --ink: #1a1714;
    --ink-2: #45403a;
    --muted: #7a736a;
    --faint: #a9a297;
    --brand: #f2520c;
    --brand-ink: #c2410c;
    --brand-soft: #fff1e7;
    --brand-border: #fdd2b5;
    --ok: #15803d;
    --ok-dot: #22c55e;
    --ok-soft: #ecfbf1;
    --ok-border: #bbebcb;
    --warn: #b45309;
    --warn-dot: #f59e0b;
    --warn-soft: #fff8e6;
    --warn-border: #fbe1a6;
    --err: #c81e1e;
    --err-dot: #ef4444;
    --err-soft: #fef1f1;
    --err-border: #fbcaca;
    --info: #1d4ed8;
    --info-soft: #eef3ff;
    --code-bg: #1b1815;
    --code-ink: #ece8e2;
    --code-border: #2c2823;
    --shadow-sm: 0 1px 2px rgba(26,23,20,.05);
    --shadow: 0 1px 2px rgba(26,23,20,.04), 0 6px 20px -8px rgba(26,23,20,.08);
    --shadow-lg: 0 24px 60px -12px rgba(26,23,20,.28);
    --grad: linear-gradient(90deg, #ffd800 0%, #ffaf00 25%, #ff8205 50%, #fa500f 75%, #e10500 100%);
    --r-sm: 7px;
    --r: 12px;
    --r-lg: 16px;
    --sidebar-w: 248px;
    --font: "Inter", "HarmonyOS Sans SC", "MiSans", -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    --mono: "JetBrains Mono", "Cascadia Code", "SF Mono", ui-monospace, Menlo, Consolas, monospace;
  }
  [data-theme="dark"] {
    --bg: #0d0c0b;
    --bg-elev: #161412;
    --surface-2: #1d1a17;
    --surface-3: #26221e;
    --border: #2a2622;
    --border-strong: #3b3630;
    --ink: #f4f1ec;
    --ink-2: #d4cfc7;
    --muted: #9c958b;
    --faint: #6f685f;
    --brand: #ff6a1f;
    --brand-ink: #ff8a4c;
    --brand-soft: rgba(255,106,31,.10);
    --brand-border: rgba(255,106,31,.32);
    --ok: #4ade80;
    --ok-soft: rgba(34,197,94,.10);
    --ok-border: rgba(74,222,128,.28);
    --warn: #fbbf24;
    --warn-soft: rgba(245,158,11,.10);
    --warn-border: rgba(251,191,36,.28);
    --err: #f87171;
    --err-soft: rgba(239,68,68,.10);
    --err-border: rgba(248,113,113,.28);
    --info: #93b4ff;
    --info-soft: rgba(96,140,255,.10);
    --code-bg: #0a0908;
    --code-border: #24201c;
    --shadow-sm: 0 1px 2px rgba(0,0,0,.3);
    --shadow: 0 1px 2px rgba(0,0,0,.35), 0 8px 24px -10px rgba(0,0,0,.5);
    --shadow-lg: 0 30px 80px -10px rgba(0,0,0,.7);
  }

  * { box-sizing: border-box; }
  html, body { height: 100%; }
  body {
    margin: 0; font-family: var(--font); background: var(--bg); color: var(--ink);
    font-size: 13.5px; line-height: 1.5; -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility;
  }
  ::selection { background: var(--brand); color: #fff; }
  a { color: var(--brand-ink); }
  .mono { font-family: var(--mono); font-variant-numeric: tabular-nums; letter-spacing: -.01em; }
  .num { font-variant-numeric: tabular-nums; }
  .muted { color: var(--muted); }
  .hidden { display: none !important; }
  .i { width: 16px; height: 16px; flex-shrink: 0; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
  .i.sm { width: 14px; height: 14px; }
  .i.lg { width: 20px; height: 20px; }
  .row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
  .spacer { flex: 1; }
  .grad-line { height: 3px; background: var(--grad); }

  /* Scrollbars */
  * { scrollbar-width: thin; scrollbar-color: var(--border-strong) transparent; }
  *::-webkit-scrollbar { width: 10px; height: 10px; }
  *::-webkit-scrollbar-thumb { background: var(--border-strong); border-radius: 99px; border: 3px solid transparent; background-clip: content-box; }

  /* ---------- Buttons ---------- */
  button { font-family: inherit; }
  .btn {
    cursor: pointer; border: 1px solid var(--border); background: var(--bg-elev); color: var(--ink);
    height: 34px; padding: 0 13px; border-radius: 9px; font-size: 13px; font-weight: 550;
    display: inline-flex; align-items: center; justify-content: center; gap: 7px; white-space: nowrap;
    transition: background .15s, border-color .15s, color .15s, box-shadow .15s, transform .05s;
    box-shadow: var(--shadow-sm);
  }
  .btn:hover:not(:disabled) { border-color: var(--border-strong); background: var(--surface-2); }
  .btn:active:not(:disabled) { transform: translateY(1px); }
  .btn:focus-visible, .icon-btn:focus-visible, .nav-btn:focus-visible { outline: 2px solid var(--brand); outline-offset: 2px; }
  .btn:disabled { opacity: .5; cursor: not-allowed; }
  .btn.primary { background: var(--ink); color: var(--bg); border-color: var(--ink); }
  .btn.primary:hover:not(:disabled) { background: var(--ink-2); border-color: var(--ink-2); }
  .btn.brand { background: var(--brand); color: #fff; border-color: transparent; box-shadow: 0 1px 2px rgba(242,82,12,.3), inset 0 1px 0 rgba(255,255,255,.18); }
  .btn.brand:hover:not(:disabled) { background: var(--brand); filter: brightness(1.07); }
  .btn.danger { color: var(--err); border-color: var(--err-border); }
  .btn.danger:hover:not(:disabled) { background: var(--err-soft); border-color: var(--err); }
  .btn.ghost { border-color: transparent; background: transparent; box-shadow: none; color: var(--ink-2); }
  .btn.ghost:hover:not(:disabled) { background: var(--surface-2); color: var(--ink); }
  .btn.sm { height: 28px; padding: 0 10px; font-size: 12.5px; border-radius: 7px; gap: 5px; }
  .btn.block { width: 100%; }
  .btn.lg { height: 42px; font-size: 14px; border-radius: 10px; }
  .btn.loading .i { animation: spin .8s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  .icon-btn {
    cursor: pointer; width: 30px; height: 30px; border-radius: 8px; border: 1px solid transparent; background: transparent;
    color: var(--muted); display: inline-grid; place-items: center; transition: .15s; padding: 0;
  }
  .icon-btn:hover:not(:disabled) { background: var(--surface-2); color: var(--ink); border-color: var(--border); }
  .icon-btn.danger:hover:not(:disabled) { color: var(--err); background: var(--err-soft); border-color: var(--err-border); }
  .icon-btn:disabled { opacity: .35; cursor: not-allowed; }

  /* ---------- Inputs ---------- */
  input, select, textarea {
    background: var(--bg-elev); color: var(--ink); border: 1px solid var(--border);
    border-radius: 9px; padding: 0 11px; height: 36px; font-size: 13.5px; font-family: inherit;
    transition: border-color .15s, box-shadow .15s; box-shadow: var(--shadow-sm);
  }
  textarea { height: auto; padding: 10px 12px; resize: vertical; line-height: 1.55; }
  select { padding-right: 30px; appearance: none; cursor: pointer;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%238a8278' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");
    background-repeat: no-repeat; background-position: right 9px center; background-size: 15px; }
  input::placeholder, textarea::placeholder { color: var(--faint); }
  input:focus, select:focus, textarea:focus { outline: none; border-color: var(--brand); box-shadow: 0 0 0 3px var(--brand-soft); }
  label.lbl { display: block; font-size: 12px; font-weight: 600; color: var(--ink-2); margin-bottom: 6px; }
  .hint { font-size: 11.5px; color: var(--muted); margin-top: 5px; }
  .field { margin-bottom: 14px; }
  .field input, .field select, .field textarea { width: 100%; }
  .fields-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .search { position: relative; display: inline-flex; align-items: center; }
  .search .i { position: absolute; left: 11px; color: var(--faint); pointer-events: none; }
  .search input { padding-left: 34px; width: 100%; }
  .search kbd { position: absolute; right: 8px; }
  kbd {
    font-family: var(--mono); font-size: 10.5px; color: var(--muted); background: var(--surface-2);
    border: 1px solid var(--border); border-bottom-width: 2px; border-radius: 5px; padding: 0 5px; line-height: 16px;
  }
  .err-text { color: var(--err); font-size: 12.5px; min-height: 18px; margin: 4px 0 6px; }

  /* Switch */
  .switch { position: relative; width: 38px; height: 22px; flex-shrink: 0; display: inline-block; }
  .switch input { opacity: 0; width: 0; height: 0; position: absolute; }
  .switch span { position: absolute; inset: 0; background: var(--surface-3); border: 1px solid var(--border-strong); border-radius: 99px; cursor: pointer; transition: .18s; }
  .switch span::before { content: ""; position: absolute; width: 16px; height: 16px; left: 2px; top: 2px; background: #fff; border-radius: 50%; transition: .18s; box-shadow: 0 1px 3px rgba(0,0,0,.25); }
  .switch input:checked + span { background: var(--brand); border-color: var(--brand); }
  .switch input:checked + span::before { transform: translateX(16px); }
  .switch input:focus-visible + span { outline: 2px solid var(--brand); outline-offset: 2px; }
  .switch-btn { position: relative; width: 38px; height: 22px; border-radius: 99px; border: 1px solid var(--border-strong); background: var(--surface-3); cursor: pointer; padding: 0; transition: .18s; flex-shrink: 0; }
  .switch-btn::before { content: ""; position: absolute; width: 16px; height: 16px; left: 2px; top: 2px; background: #fff; border-radius: 50%; transition: .18s; box-shadow: 0 1px 3px rgba(0,0,0,.25); }
  .switch-btn.on { background: var(--ok-dot); border-color: var(--ok-dot); }
  .switch-btn.on::before { transform: translateX(16px); }

  /* Segmented */
  .seg { display: inline-flex; background: var(--surface-2); border: 1px solid var(--border); border-radius: 9px; padding: 3px; gap: 2px; }
  .seg button { border: none; background: transparent; height: 26px; padding: 0 11px; border-radius: 6px; font-size: 12.5px; font-weight: 550; color: var(--muted); cursor: pointer; display: inline-flex; align-items: center; gap: 6px; transition: .15s; white-space: nowrap; }
  .seg button:hover { color: var(--ink); }
  .seg button.active { background: var(--bg-elev); color: var(--ink); box-shadow: 0 1px 2px rgba(0,0,0,.08), 0 0 0 1px var(--border); }
  .seg .cnt { font-size: 11px; color: var(--faint); font-family: var(--mono); }

  /* Pills */
  .pill {
    display: inline-flex; align-items: center; gap: 5px; font-size: 11.5px; font-weight: 550; line-height: 1;
    height: 22px; padding: 0 8px; border-radius: 99px; border: 1px solid var(--border);
    background: var(--surface-2); color: var(--ink-2); white-space: nowrap;
  }
  .pill .i { width: 12px; height: 12px; }
  .pill.ok { background: var(--ok-soft); border-color: var(--ok-border); color: var(--ok); }
  .pill.brand { background: var(--brand-soft); border-color: var(--brand-border); color: var(--brand-ink); }
  .pill.warn { background: var(--warn-soft); border-color: var(--warn-border); color: var(--warn); }
  .pill.err { background: var(--err-soft); border-color: var(--err-border); color: var(--err); }
  .pill.info { background: var(--info-soft); border-color: transparent; color: var(--info); }
  .pill.plain { background: transparent; }
  .dot { width: 7px; height: 7px; border-radius: 50%; background: currentColor; flex-shrink: 0; }
  .dot.live { box-shadow: 0 0 0 0 currentColor; animation: pulse 2s infinite; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 0 color-mix(in srgb, currentColor 55%, transparent); } 70% { box-shadow: 0 0 0 6px transparent; } 100% { box-shadow: 0 0 0 0 transparent; } }

  /* ---------- Login ---------- */
  .login { min-height: 100vh; display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); }
  .login-art {
    position: relative; overflow: hidden; background: #110f0d; color: #f4f1ec;
    padding: 48px 56px; display: flex; flex-direction: column; justify-content: space-between;
  }
  .login-art::before {
    content: ""; position: absolute; inset: 0;
    background-image: linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
    background-size: 32px 32px; mask-image: radial-gradient(ellipse at 30% 40%, #000 30%, transparent 75%);
  }
  .login-art > * { position: relative; }
  .art-copy h1 { font-size: 40px; line-height: 1.08; letter-spacing: -.035em; margin: 26px 0 14px; font-weight: 750; }
  .art-copy h1 em { font-style: normal; background: var(--grad); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .art-copy p { color: #a59e94; max-width: 440px; font-size: 14px; margin: 0; }
  .art-feats { display: grid; gap: 10px; margin-top: 28px; }
  .art-feats div { display: flex; align-items: center; gap: 10px; color: #cfc9c0; font-size: 13px; }
  .art-feats .i { color: #ff8205; }
  .stripes { display: grid; gap: 0; margin-top: 40px; }
  .stripes i { display: block; height: 16px; }
  .stripes i:nth-child(1) { background: #ffd800; width: 34%; }
  .stripes i:nth-child(2) { background: #ffaf00; width: 46%; }
  .stripes i:nth-child(3) { background: #ff8205; width: 58%; }
  .stripes i:nth-child(4) { background: #fa500f; width: 70%; }
  .stripes i:nth-child(5) { background: #e10500; width: 82%; }
  .art-foot { font-family: var(--mono); font-size: 11px; color: #6f685f; letter-spacing: .04em; margin-top: 18px; }
  .login-panel { display: grid; place-items: center; padding: 32px 24px; }
  .login-card { width: 100%; max-width: 380px; }
  .login-card h2 { font-size: 24px; letter-spacing: -.025em; margin: 0 0 6px; }
  .login-card .sub { color: var(--muted); font-size: 13px; margin: 0 0 26px; }
  .login-card .field input { height: 42px; }
  .secure-note { display: flex; gap: 8px; align-items: flex-start; margin-top: 22px; padding: 11px 12px; border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); font-size: 12px; }
  .secure-note .i { margin-top: 1px; color: var(--ok); }

  /* ---------- Brand ---------- */
  .brand { display: flex; align-items: center; gap: 11px; }
  .logo { width: 32px; height: 32px; border-radius: 9px; background: #17140f; display: grid; place-items: center; flex-shrink: 0; box-shadow: inset 0 0 0 1px rgba(255,255,255,.06); }
  .logo svg { width: 20px; height: 20px; shape-rendering: crispEdges; }
  .brand-name { font-weight: 700; font-size: 14.5px; letter-spacing: -.02em; line-height: 1.15; }
  .brand-name small { display: block; font-weight: 500; font-size: 11px; color: var(--muted); letter-spacing: 0; font-family: var(--mono); }
  .login-art .brand-name small { color: #8a8378; }

  /* ---------- Shell ---------- */
  .shell { display: grid; grid-template-columns: var(--sidebar-w) minmax(0, 1fr); min-height: 100vh; }
  .sidebar {
    background: var(--bg-elev); border-right: 1px solid var(--border);
    display: flex; flex-direction: column; position: sticky; top: 0; height: 100vh; z-index: 40;
  }
  .side-top { padding: 18px 18px 16px; }
  .nav { display: flex; flex-direction: column; gap: 2px; padding: 6px 12px; flex: 1; overflow-y: auto; }
  .nav-label { font-size: 10.5px; font-weight: 650; text-transform: uppercase; letter-spacing: .08em; color: var(--faint); padding: 12px 10px 6px; }
  .nav-btn {
    position: relative; display: flex; align-items: center; gap: 11px; width: 100%; border: none;
    background: transparent; color: var(--ink-2); height: 36px; padding: 0 10px; border-radius: 8px;
    font-size: 13.5px; font-weight: 550; cursor: pointer; text-align: left; transition: background .12s, color .12s;
  }
  .nav-btn .i { color: var(--muted); transition: color .12s; }
  .nav-btn:hover { background: var(--surface-2); color: var(--ink); }
  .nav-btn.active { background: var(--surface-2); color: var(--ink); }
  .nav-btn.active::before { content: ""; position: absolute; left: -12px; top: 8px; bottom: 8px; width: 3px; border-radius: 0 3px 3px 0; background: var(--brand); }
  .nav-btn.active .i { color: var(--brand); }
  .nav-badge { margin-left: auto; font-size: 11px; font-family: var(--mono); min-width: 22px; height: 19px; padding: 0 6px; border-radius: 99px; display: inline-grid; place-items: center; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); }
  .nav-btn.active .nav-badge { background: var(--bg-elev); }
  .nav-badge.alert { background: var(--err-soft); border-color: var(--err-border); color: var(--err); }
  .side-foot { padding: 12px; border-top: 1px solid var(--border); display: grid; gap: 10px; }
  .status-card { border: 1px solid var(--border); background: var(--surface-2); border-radius: 10px; padding: 10px 12px; display: grid; gap: 6px; }
  .status-line { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 12px; }
  .status-line .k { color: var(--muted); }
  .status-main { display: flex; align-items: center; gap: 8px; font-weight: 600; font-size: 12.5px; }
  .status-main.ok { color: var(--ok); } .status-main.warn { color: var(--warn); } .status-main.err { color: var(--err); }
  .status-main span.t { color: var(--ink); }
  .side-actions { display: flex; align-items: center; gap: 6px; }
  .side-actions .seg { flex: 1; }
  .side-actions .seg button { flex: 1; justify-content: center; padding: 0; }

  .main-wrap { min-width: 0; display: flex; flex-direction: column; }
  .topbar {
    position: sticky; top: 0; z-index: 30; height: 56px; display: flex; align-items: center; gap: 12px;
    padding: 0 28px; background: color-mix(in srgb, var(--bg) 82%, transparent);
    backdrop-filter: saturate(1.4) blur(12px); -webkit-backdrop-filter: saturate(1.4) blur(12px);
    border-bottom: 1px solid var(--border);
  }
  .crumbs { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--muted); min-width: 0; }
  .crumbs b { color: var(--ink); font-weight: 600; }
  .crumbs .i { color: var(--faint); width: 14px; height: 14px; }
  .sync-info { font-size: 12px; color: var(--muted); display: flex; align-items: center; gap: 6px; }
  #btnMenu { display: none; }
  .main { width: 100%; max-width: 1280px; margin: 0 auto; padding: 28px 28px 64px; }
  .view { animation: fadeUp .28s ease both; }
  @keyframes fadeUp { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
  .page-head { display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; margin-bottom: 22px; }
  .page-head h1 { margin: 0; font-size: 24px; font-weight: 720; letter-spacing: -.03em; line-height: 1.2; }
  .page-head p { margin: 5px 0 0; font-size: 13px; color: var(--muted); max-width: 640px; }
  .page-head p.mono { font-size: 11.5px; }

  /* ---------- Cards ---------- */
  .card { background: var(--bg-elev); border: 1px solid var(--border); border-radius: var(--r-lg); box-shadow: var(--shadow); min-width: 0; }
  .card-pad { padding: 18px 20px; }
  .card-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; padding: 15px 20px; border-bottom: 1px solid var(--border); }
  .card-head.flat { border-bottom: none; padding-bottom: 4px; }
  .card-title { margin: 0; font-size: 14px; font-weight: 650; letter-spacing: -.01em; display: flex; align-items: center; gap: 8px; }
  .card-title .i { color: var(--muted); }
  .card-desc { font-size: 12px; color: var(--muted); margin-top: 2px; }
  .card-body { padding: 18px 20px; }
  .grid { display: grid; gap: 16px; }
  .g-ov { grid-template-columns: minmax(0, 1.65fr) minmax(0, 1fr); margin-bottom: 16px; }
  .g-ov2 { grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); }
  .stack { display: grid; gap: 16px; align-content: start; }

  /* KPI */
  .kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-bottom: 16px; }
  .kpi { position: relative; overflow: hidden; background: var(--bg-elev); border: 1px solid var(--border); border-radius: var(--r-lg); padding: 16px 18px 16px; box-shadow: var(--shadow); display: flex; flex-direction: column; gap: 10px; min-height: 136px; }
  .kpi.feature::after { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px; background: var(--grad); }
  .kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .kpi-label { font-size: 12px; color: var(--muted); font-weight: 600; display: flex; align-items: center; gap: 7px; }
  .kpi-label .i { width: 14px; height: 14px; }
  .kpi-body { display: flex; align-items: flex-end; justify-content: space-between; gap: 10px; flex: 1; }
  .kpi-val { font-size: 27px; font-weight: 720; letter-spacing: -.035em; line-height: 1.05; font-variant-numeric: tabular-nums; }
  .kpi-val small { font-size: 13px; font-weight: 600; color: var(--muted); letter-spacing: 0; margin-left: 3px; }
  .kpi-sub { font-size: 12px; color: var(--muted); margin-top: 6px; }
  .ring-wrap { position: relative; width: 62px; height: 62px; flex-shrink: 0; }
  .ring { width: 62px; height: 62px; transform: rotate(-90deg); }
  .ring circle { fill: none; stroke-width: 6; }
  .ring .ring-track { stroke: var(--surface-3); }
  .ring .ring-val { stroke: var(--ok-dot); stroke-linecap: round; transition: stroke-dashoffset .6s cubic-bezier(.2,.8,.2,1); }
  .ring.brand .ring-val { stroke: url(#gradRing); }
  .ring.warn .ring-val { stroke: var(--warn-dot); }
  .ring.low .ring-val { stroke: var(--err-dot); }
  .ring-txt { position: absolute; inset: 0; display: grid; place-items: center; font-size: 12px; font-weight: 700; font-family: var(--mono); }
  .segbar { display: flex; height: 8px; border-radius: 99px; overflow: hidden; background: var(--surface-3); gap: 2px; }
  .segbar i { display: block; height: 100%; }
  .legend { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 11.5px; color: var(--muted); margin-top: 8px; }
  .legend span { display: inline-flex; align-items: center; gap: 5px; }
  .legend i { width: 8px; height: 8px; border-radius: 2px; display: inline-block; }
  .spark { width: 100%; height: 34px; display: block; }
  .spark path.line { fill: none; stroke: var(--brand); stroke-width: 1.6; vector-effect: non-scaling-stroke; }
  .spark path.area { fill: url(#gradSpark); stroke: none; }

  /* Activity */
  .chart { display: flex; align-items: flex-end; gap: 3px; height: 168px; padding: 8px 0 0; border-bottom: 1px solid var(--border); position: relative; }
  .chart::before, .chart::after { content: ""; position: absolute; left: 0; right: 0; border-top: 1px dashed var(--border); }
  .chart::before { top: 33%; } .chart::after { top: 66%; }
  .chart i { flex: 1; min-width: 3px; max-width: 16px; border-radius: 3px 3px 1px 1px; background: linear-gradient(180deg, #ff8205, #fa500f); opacity: .9; transition: opacity .15s, transform .15s; transform-origin: bottom; position: relative; z-index: 1; }
  .chart i:hover { opacity: 1; transform: scaleY(1.03); filter: brightness(1.1); }
  .chart i.e { background: var(--err-dot); }
  .chart i.w { background: var(--warn-dot); }
  .chart-axis { display: flex; justify-content: space-between; font-size: 11px; color: var(--faint); font-family: var(--mono); margin-top: 7px; }
  .chart-empty { height: 168px; display: grid; place-items: center; color: var(--muted); font-size: 12.5px; border: 1px dashed var(--border); border-radius: 10px; }
  .chart-stats { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 12px; margin-bottom: 16px; }
  .chart-stats div { border-left: 2px solid var(--border); padding-left: 10px; }
  .chart-stats .k { font-size: 11.5px; color: var(--muted); }
  .chart-stats .v { font-size: 17px; font-weight: 700; letter-spacing: -.02em; font-variant-numeric: tabular-nums; }

  .dist-row { display: grid; grid-template-columns: minmax(84px, 148px) 1fr 36px; align-items: center; gap: 10px; font-size: 12.5px; padding: 6px 0; }
  .dist-row .lbl2 { display: flex; align-items: center; gap: 7px; color: var(--ink-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .dist-row .n { text-align: right; font-family: var(--mono); color: var(--muted); font-size: 12px; }
  .meter { height: 6px; background: var(--surface-3); border-radius: 99px; overflow: hidden; }
  .meter > i { display: block; height: 100%; border-radius: 99px; background: var(--ok-dot); transition: width .5s cubic-bezier(.2,.8,.2,1); }
  .meter > i.brand { background: var(--grad); }
  .meter > i.warn { background: var(--warn-dot); }
  .meter > i.low { background: var(--err-dot); }
  .meter > i.neutral { background: var(--ink-2); opacity: .55; }
  .sub-title { font-size: 11px; font-weight: 650; letter-spacing: .07em; text-transform: uppercase; color: var(--faint); margin: 16px 0 6px; }
  .sub-title:first-child { margin-top: 0; }

  /* Connect */
  .kv-strip { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
  .kv-box { border: 1px solid var(--border); background: var(--surface-2); border-radius: 10px; padding: 8px 8px 8px 12px; display: flex; align-items: center; gap: 8px; min-width: 0; }
  .kv-box .k { font-size: 11px; color: var(--muted); font-weight: 600; }
  .kv-box .v { font-family: var(--mono); font-size: 12.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .kv-box > div { min-width: 0; flex: 1; }
  .code-wrap { position: relative; border-radius: 12px; background: var(--code-bg); border: 1px solid var(--code-border); overflow: hidden; }
  .code-bar { display: flex; align-items: center; gap: 6px; padding: 8px 10px 8px 14px; border-bottom: 1px solid var(--code-border); }
  .code-bar .dots { display: flex; gap: 6px; margin-right: 6px; }
  .code-bar .dots i { width: 10px; height: 10px; border-radius: 50%; background: #3a342e; }
  .code-bar .seg { background: rgba(255,255,255,.04); border-color: rgba(255,255,255,.07); }
  .code-bar .seg button { color: #9c958b; }
  .code-bar .seg button:hover { color: #ece8e2; }
  .code-bar .seg button.active { background: rgba(255,255,255,.1); color: #fff; box-shadow: none; }
  .code-bar .icon-btn { color: #9c958b; }
  .code-bar .icon-btn:hover { background: rgba(255,255,255,.08); color: #fff; border-color: transparent; }
  pre.code { margin: 0; padding: 14px 16px 16px; overflow-x: auto; font-family: var(--mono); font-size: 12.5px; line-height: 1.7; color: var(--code-ink); }
  .t-s { color: #a8d99c; } .t-k { color: #ffae6b; } .t-kw { color: #8fb8ff; } .t-f { color: #c9a8ff; }

  /* Mini account list (overview) */
  .mini-acc { display: grid; grid-template-columns: auto minmax(0,1fr) 128px; align-items: center; gap: 12px; padding: 11px 20px; border-bottom: 1px solid var(--border); cursor: pointer; transition: background .12s; }
  .mini-acc:last-child { border-bottom: none; }
  .mini-acc:hover { background: var(--surface-2); }
  .mini-acc .nm { font-weight: 600; font-size: 13px; display: flex; align-items: center; gap: 6px; min-width: 0; }
  .mini-acc .nm span { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .mini-acc .sb { font-size: 11.5px; color: var(--muted); font-family: var(--mono); }
  .mini-acc .rt { text-align: right; font-size: 11.5px; font-family: var(--mono); color: var(--muted); }
  .mini-acc .rt b { color: var(--ink); font-size: 12.5px; }
  .mini-acc .meter { margin-top: 5px; }

  /* Avatar */
  .avatar { width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; font-weight: 700; font-size: 14px; flex-shrink: 0;
    color: hsl(var(--h) 70% 32%); background: hsl(var(--h) 85% 93%); border: 1px solid hsl(var(--h) 60% 84%); }
  [data-theme="dark"] .avatar { color: hsl(var(--h) 85% 75%); background: hsl(var(--h) 45% 16%); border-color: hsl(var(--h) 40% 26%); }
  .avatar.sm { width: 30px; height: 30px; border-radius: 8px; font-size: 12.5px; }

  /* ---------- Accounts ---------- */
  .toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 16px; }
  .toolbar .search { width: 300px; max-width: 100%; }
  .acc-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 440px), 1fr)); gap: 16px; }
  .acc { background: var(--bg-elev); border: 1px solid var(--border); border-radius: var(--r-lg); box-shadow: var(--shadow); display: flex; flex-direction: column; transition: border-color .15s, box-shadow .15s; position: relative; overflow: hidden; }
  .acc:hover { border-color: var(--border-strong); }
  .acc.off { opacity: .72; }
  .acc.off .acc-head .avatar { filter: grayscale(1); }
  .acc.alert { border-color: var(--err-border); }
  .acc.alert::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px; background: var(--err-dot); }
  .acc-head { display: flex; align-items: center; gap: 12px; padding: 16px 18px 0; }
  .acc-id { min-width: 0; flex: 1; }
  .acc-name { font-weight: 650; font-size: 14.5px; letter-spacing: -.01em; display: flex; align-items: center; gap: 7px; min-width: 0; }
  .acc-name > span:first-child { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .prio { font-family: var(--mono); font-size: 10.5px; font-weight: 600; color: var(--muted); border: 1px solid var(--border); border-radius: 5px; padding: 1px 5px; flex-shrink: 0; }
  .acc-sub { font-size: 12px; color: var(--muted); font-family: var(--mono); margin-top: 1px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .badges { display: flex; flex-wrap: wrap; gap: 6px; padding: 12px 18px 0; }
  .pools { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; padding: 14px 18px 16px; }
  .pool { border: 1px solid var(--border); border-radius: 11px; padding: 11px 12px; background: var(--surface-2); min-width: 0; }
  .pool.vibe { background: linear-gradient(180deg, var(--brand-soft), transparent 140%); border-color: var(--brand-border); }
  .pool-top { display: flex; justify-content: space-between; align-items: center; font-size: 11.5px; color: var(--muted); font-weight: 600; gap: 6px; }
  .pool-val { margin: 5px 0 8px; font-family: var(--mono); font-size: 12px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .pool-val b { font-size: 18px; color: var(--ink); font-weight: 700; letter-spacing: -.03em; margin-right: 3px; }
  .pool-foot { display: flex; justify-content: space-between; gap: 6px; font-size: 11px; color: var(--muted); font-family: var(--mono); margin-top: 7px; white-space: nowrap; }
  .pool-empty { font-size: 12px; color: var(--faint); margin-top: 10px; font-family: var(--mono); }
  .acc-foot { margin-top: auto; display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 9px 12px 9px 18px; border-top: 1px solid var(--border); background: color-mix(in srgb, var(--surface-2) 55%, transparent); }
  .acc-stats { display: flex; flex-wrap: wrap; gap: 4px 14px; font-size: 11.5px; color: var(--muted); }
  .acc-stats b { color: var(--ink-2); font-family: var(--mono); font-weight: 600; }
  .acc-stats b.e { color: var(--err); }
  .acc-actions { display: flex; align-items: center; gap: 2px; flex-shrink: 0; }

  /* Empty */
  .empty { text-align: center; padding: 48px 20px; color: var(--muted); }
  .empty .em-ic { width: 52px; height: 52px; border-radius: 14px; margin: 0 auto 14px; display: grid; place-items: center; background: var(--surface-2); border: 1px solid var(--border); color: var(--faint); }
  .empty .em-ic .i { width: 24px; height: 24px; }
  .empty h4 { margin: 0 0 4px; font-size: 14px; color: var(--ink); }
  .empty p { margin: 0 0 16px; font-size: 12.5px; }
  .acc-grid .empty { grid-column: 1 / -1; background: var(--bg-elev); border: 1px dashed var(--border-strong); border-radius: var(--r-lg); }

  /* ---------- Models ---------- */
  .g-models { grid-template-columns: minmax(0, 1fr) minmax(0, 440px); align-items: start; }
  .model-list { max-height: calc(100vh - 290px); min-height: 280px; overflow-y: auto; }
  .model-item { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 11px 20px; border-bottom: 1px solid var(--border); transition: background .12s; }
  .model-item:last-child { border-bottom: none; }
  .model-item:hover { background: var(--surface-2); }
  .model-item.sel { background: var(--brand-soft); }
  .model-main { min-width: 0; }
  .model-id { font-family: var(--mono); font-size: 13px; font-weight: 600; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .model-meta { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 5px; align-items: center; }
  .chip { font-family: var(--mono); font-size: 11px; color: var(--muted); background: var(--surface-2); border: 1px solid var(--border); border-radius: 5px; padding: 0 6px; line-height: 18px; }
  .model-item .acts { display: flex; gap: 4px; flex-shrink: 0; opacity: .75; transition: opacity .12s; }
  .model-item:hover .acts { opacity: 1; }
  .pg { position: sticky; top: 76px; }
  .pg-meta { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; min-height: 22px; }
  .pg-out { border: 1px solid var(--border); background: var(--surface-2); border-radius: 12px; padding: 14px 15px; min-height: 140px; max-height: 420px; overflow-y: auto; white-space: pre-wrap; word-break: break-word; font-size: 13.5px; line-height: 1.65; }
  .pg-out.placeholder { color: var(--faint); display: grid; place-items: center; text-align: center; font-size: 12.5px; }
  .pg-out.err { border-color: var(--err-border); background: var(--err-soft); color: var(--err); font-family: var(--mono); font-size: 12px; }
  .pg-out.busy { color: var(--muted); }
  .typing { display: inline-flex; gap: 4px; margin-right: 8px; vertical-align: middle; }
  .typing i { width: 6px; height: 6px; border-radius: 50%; background: var(--brand); animation: blink 1.2s infinite both; }
  .typing i:nth-child(2) { animation-delay: .2s; } .typing i:nth-child(3) { animation-delay: .4s; }
  @keyframes blink { 0%, 80%, 100% { opacity: .2; } 40% { opacity: 1; } }
  details.think { border: 1px solid var(--warn-border); background: var(--warn-soft); border-radius: 10px; padding: 9px 12px; margin-bottom: 10px; font-size: 12.5px; }
  details.think summary { cursor: pointer; font-weight: 650; color: var(--warn); display: flex; align-items: center; gap: 6px; list-style: none; }
  details.think summary::-webkit-details-marker { display: none; }
  details.think[open] summary { margin-bottom: 6px; }
  details.think div { white-space: pre-wrap; color: var(--ink-2); max-height: 220px; overflow-y: auto; }
  .pg-row { display: grid; grid-template-columns: minmax(0, 1fr) 104px 88px; gap: 10px; }
  .pg-actions { display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 16px; }

  /* ---------- Logs ---------- */
  .tbl-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th, td { text-align: left; padding: 10px 14px; border-bottom: 1px solid var(--border); white-space: nowrap; }
  th { color: var(--muted); font-weight: 600; font-size: 11.5px; background: var(--surface-2); position: sticky; top: 0; }
  th:first-child, td:first-child { padding-left: 20px; }
  th:last-child, td:last-child { padding-right: 20px; }
  tbody tr { cursor: pointer; transition: background .1s; }
  tbody tr:hover { background: var(--surface-2); }
  tbody tr:last-child td { border-bottom: none; }
  tbody tr.no-hover { cursor: default; } tbody tr.no-hover:hover { background: transparent; }
  td.r, th.r { text-align: right; }
  .t-time { color: var(--ink-2); }
  .t-time span { display: block; color: var(--faint); font-size: 11px; }
  .status { display: inline-flex; align-items: center; gap: 6px; font-family: var(--mono); font-weight: 600; font-size: 12px; }
  .status .dot { width: 8px; height: 8px; }
  .s-ok { color: var(--ok); } .s-warn { color: var(--warn); } .s-err { color: var(--err); }
  .tag { font-family: var(--mono); font-size: 10.5px; font-weight: 600; padding: 2px 6px; border-radius: 5px; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); }
  .tag.sse { color: var(--info); background: var(--info-soft); border-color: transparent; }
  .lat { display: flex; align-items: center; gap: 10px; justify-content: flex-end; }
  .lat .meter { width: 70px; height: 4px; }
  .lat span { min-width: 58px; text-align: right; }
  .err-snip { color: var(--err); max-width: 260px; overflow: hidden; text-overflow: ellipsis; display: block; font-size: 11.5px; }

  /* ---------- Settings ---------- */
  .g-set { grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); align-items: start; }
  .set-row { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 14px 0; border-bottom: 1px solid var(--border); }
  .set-row:first-child { padding-top: 2px; }
  .set-row strong { font-size: 13.5px; font-weight: 600; display: block; }
  .set-row .d { color: var(--muted); font-size: 12px; margin-top: 2px; }
  .key-row { display: flex; align-items: center; gap: 10px; padding: 10px 10px 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: var(--surface-2); margin-bottom: 8px; }
  .key-row .ki { width: 30px; height: 30px; border-radius: 8px; display: grid; place-items: center; background: var(--bg-elev); border: 1px solid var(--border); color: var(--brand); flex-shrink: 0; }
  .key-row .kv { flex: 1; min-width: 0; font-family: var(--mono); font-size: 12.5px; word-break: break-all; }
  .key-row .kv small { display: block; font-size: 10.5px; color: var(--faint); font-family: var(--font); }
  .env-list { display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 0; font-size: 12.5px; }
  .env-list div { padding: 9px 0; border-bottom: 1px solid var(--border); }
  .env-list div:nth-last-child(-n+2) { border-bottom: none; }
  .env-list .k { color: var(--muted); padding-right: 22px; }
  .env-list .v { font-family: var(--mono); word-break: break-all; }

  /* ---------- Dialogs ---------- */
  dialog {
    background: var(--bg-elev); color: var(--ink); border: 1px solid var(--border);
    border-radius: 18px; padding: 0; width: calc(100% - 32px); max-width: 460px; box-shadow: var(--shadow-lg);
  }
  dialog[open] { animation: pop .2s cubic-bezier(.2,.9,.3,1.2); }
  @keyframes pop { from { opacity: 0; transform: translateY(8px) scale(.97); } to { opacity: 1; transform: none; } }
  dialog::backdrop { background: rgba(12,10,8,.5); backdrop-filter: blur(3px); }
  .dlg-head { display: flex; gap: 14px; align-items: flex-start; padding: 20px 22px 6px; }
  .dlg-ic { width: 40px; height: 40px; border-radius: 11px; display: grid; place-items: center; flex-shrink: 0; background: var(--surface-2); border: 1px solid var(--border); color: var(--ink-2); }
  .dlg-ic.brand { background: var(--brand-soft); border-color: var(--brand-border); color: var(--brand-ink); }
  .dlg-ic.danger { background: var(--err-soft); border-color: var(--err-border); color: var(--err); }
  .dlg-head h3 { margin: 0; font-size: 16px; letter-spacing: -.01em; }
  .dlg-head p { margin: 3px 0 0; font-size: 12.5px; color: var(--muted); }
  .dlg-head .icon-btn { margin-left: auto; margin-top: -4px; margin-right: -6px; }
  .dlg-body { padding: 14px 22px 4px; }
  .dlg-foot { display: flex; justify-content: flex-end; gap: 8px; padding: 12px 22px 20px; }
  .oauth-box { border: 1px solid var(--brand-border); background: var(--brand-soft); border-radius: 12px; padding: 14px; }
  .oauth-state { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
  .oauth-url { font-family: var(--mono); font-size: 11.5px; word-break: break-all; color: var(--muted); background: var(--bg-elev); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; margin-bottom: 10px; max-height: 76px; overflow-y: auto; }
  .oauth-url a { color: inherit; text-decoration: none; }
  .oauth-url a:hover { color: var(--brand-ink); }
  .device-code { font-family: var(--mono); font-size: 26px; font-weight: 800; letter-spacing: .16em; color: var(--brand-ink); }
  .steps { display: grid; gap: 8px; margin: 2px 0 14px; padding: 0; list-style: none; counter-reset: s; }
  .steps li { display: flex; gap: 10px; font-size: 12.5px; color: var(--ink-2); counter-increment: s; }
  .steps li::before { content: counter(s); width: 20px; height: 20px; border-radius: 50%; display: grid; place-items: center; font-size: 11px; font-weight: 700; background: var(--surface-2); border: 1px solid var(--border); color: var(--muted); flex-shrink: 0; }

  dialog.drawer { margin: 0 0 0 auto; height: 100vh; max-height: 100vh; width: min(520px, 100vw); max-width: none; border-radius: 0; border-width: 0 0 0 1px; display: none; flex-direction: column; }
  dialog.drawer[open] { display: flex; animation: slideIn .24s cubic-bezier(.2,.8,.2,1); }
  @keyframes slideIn { from { transform: translateX(40px); opacity: 0; } to { transform: none; opacity: 1; } }
  .drawer .dlg-head { padding: 20px 22px 16px; border-bottom: 1px solid var(--border); }
  .drawer .dlg-body { flex: 1; overflow-y: auto; padding: 20px 22px; }
  .detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 18px; }
  .detail-grid > div { border: 1px solid var(--border); background: var(--surface-2); border-radius: 10px; padding: 10px 12px; min-width: 0; }
  .detail-grid .k { font-size: 11px; color: var(--muted); font-weight: 600; }
  .detail-grid .v { font-family: var(--mono); font-size: 13px; margin-top: 2px; word-break: break-all; }
  .detail-grid .full { grid-column: 1 / -1; }
  .tok-bar { display: flex; height: 10px; border-radius: 99px; overflow: hidden; background: var(--surface-3); margin: 8px 0 10px; }
  .tok-bar i { display: block; height: 100%; }
  pre.err-pre { margin: 0; white-space: pre-wrap; word-break: break-word; font-family: var(--mono); font-size: 12px; line-height: 1.6; padding: 12px 14px; border-radius: 10px; background: var(--err-soft); border: 1px solid var(--err-border); color: var(--err); }

  /* Toasts */
  #toasts { position: fixed; right: 20px; bottom: 20px; z-index: 200; display: flex; flex-direction: column; gap: 8px; align-items: flex-end; pointer-events: none; }
  .toast { pointer-events: auto; display: flex; align-items: center; gap: 10px; min-width: 220px; max-width: 380px; background: var(--ink); color: var(--bg); padding: 11px 14px; border-radius: 11px; font-size: 13px; font-weight: 550; box-shadow: var(--shadow-lg); animation: toastIn .22s cubic-bezier(.2,.9,.3,1.2); }
  .toast.out { animation: toastOut .2s ease forwards; }
  .toast .ti { width: 20px; height: 20px; border-radius: 50%; display: grid; place-items: center; flex-shrink: 0; background: rgba(255,255,255,.14); }
  [data-theme="dark"] .toast .ti { background: rgba(0,0,0,.08); }
  .toast.ok .ti { background: var(--ok-dot); color: #fff; }
  .toast.err .ti { background: var(--err-dot); color: #fff; }
  .toast .ti .i { width: 12px; height: 12px; stroke-width: 3; }
  @keyframes toastIn { from { opacity: 0; transform: translateY(10px) scale(.96); } to { opacity: 1; transform: none; } }
  @keyframes toastOut { to { opacity: 0; transform: translateX(20px); } }

  .scrim { display: none; }

  /* Password visibility toggle & remember row */
  .pw-wrap { position: relative; display: flex; align-items: center; }
  .pw-wrap input { padding-right: 40px; width: 100%; }
  .pw-toggle {
    position: absolute; right: 5px; width: 30px; height: 30px; border-radius: 7px; border: none;
    background: transparent; color: var(--muted); cursor: pointer; display: grid; place-items: center; transition: .15s;
  }
  .pw-toggle:hover { color: var(--ink); background: var(--surface-2); }
  .remember-row {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    margin: 2px 0 12px; font-size: 12.5px; color: var(--ink-2);
  }
  .remember-chk { display: inline-flex; align-items: center; gap: 8px; cursor: pointer; user-select: none; }
  .remember-chk input[type=checkbox] {
    width: 15px; height: 15px; accent-color: var(--brand); cursor: pointer; margin: 0; padding: 0; border-radius: 4px;
  }

  /* Global alert banner */
  .alert-banner {
    display: flex; align-items: center; gap: 12px; padding: 11px 14px; margin-bottom: 18px;
    border-radius: var(--r); border: 1px solid var(--warn-border); background: var(--warn-soft); color: var(--warn);
    font-size: 13px; animation: fadeUp .2s;
  }
  .alert-banner.err { border-color: var(--err-border); background: var(--err-soft); color: var(--err); }
  .alert-banner .ab-ic { width: 28px; height: 28px; border-radius: 8px; display: grid; place-items: center; flex-shrink: 0; background: color-mix(in srgb, currentColor 12%, transparent); }
  .alert-banner .ab-txt { flex: 1; min-width: 0; line-height: 1.45; }
  .alert-banner .ab-txt strong { font-weight: 650; margin-right: 6px; }
  .alert-banner .ab-acts { display: flex; align-items: center; gap: 8px; flex-shrink: 0; flex-wrap: wrap; }

  /* Custom proxy key inline form & session footer */
  .key-add-form { display: flex; gap: 8px; margin-top: 14px; padding-top: 14px; border-top: 1px dashed var(--border); }
  .key-add-form .pw-wrap { flex: 1; min-width: 0; }
  .session-foot {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--border);
  }
  .session-foot .d { font-size: 12px; color: var(--muted); }
  .icon-btn.loading .i { animation: spin .75s linear infinite; }
  .pg-stream-chk { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; color: var(--ink-2); cursor: pointer; user-select: none; }
  .pg-stream-chk input[type=checkbox] { width: 14px; height: 14px; accent-color: var(--brand); cursor: pointer; margin: 0; padding: 0; }
  .ov-key-sel { height: 24px; font-size: 12px; font-family: var(--mono); padding: 0 24px 0 8px; border-radius: 6px; width: auto; max-width: 100%; margin-top: 2px; }
  .auto-ref-sel { height: 32px; font-size: 12.5px; width: auto; min-width: 112px; padding: 0 26px 0 10px; }

  /* ---------- Responsive ---------- */
  @media (max-width: 1180px) {
    .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .g-ov, .g-ov2 { grid-template-columns: minmax(0, 1fr); }
    .g-models { grid-template-columns: minmax(0, 1fr); }
    .pg { position: static; }
    .model-list { max-height: 460px; }
  }
  @media (max-width: 960px) {
    .login { grid-template-columns: 1fr; }
    .login-art { display: none; }
    .shell { grid-template-columns: minmax(0, 1fr); }
    .sidebar { position: fixed; left: 0; top: 0; bottom: 0; width: 272px; transform: translateX(-102%); transition: transform .25s cubic-bezier(.2,.8,.2,1); box-shadow: var(--shadow-lg); }
    .shell.nav-open .sidebar { transform: none; }
    .shell.nav-open .scrim { display: block; position: fixed; inset: 0; background: rgba(12,10,8,.45); z-index: 35; animation: fadeUp .2s; }
    #btnMenu { display: inline-grid; }
    .g-set { grid-template-columns: minmax(0, 1fr); }
    .topbar { padding: 0 16px; }
    .main { padding: 22px 16px 56px; }
  }
  @media (max-width: 620px) {
    .kpi-grid { grid-template-columns: minmax(0, 1fr); }
    .pools, .kv-strip, .fields-2, .detail-grid { grid-template-columns: 1fr; }
    .chart-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .pg-row { grid-template-columns: 1fr 1fr; }
    .pg-row > :first-child { grid-column: 1 / -1; }
    .page-head h1 { font-size: 21px; }
    .sync-info span.t { display: none; }
    .acc-foot { flex-direction: column; align-items: stretch; }
    .acc-actions { justify-content: flex-end; }
    .mini-acc { grid-template-columns: auto minmax(0,1fr) 92px; padding: 11px 16px; }
    .code-bar .dots { display: none; }
  }
  @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }
</style>
</head>
<body>

<!-- Icon Sprite -->
<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <linearGradient id="gradRing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffaf00"/><stop offset=".55" stop-color="#ff8205"/><stop offset="1" stop-color="#e10500"/></linearGradient>
    <linearGradient id="gradSpark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8205" stop-opacity=".28"/><stop offset="1" stop-color="#ff8205" stop-opacity="0"/></linearGradient>
  </defs>
  <symbol id="i-grid" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></symbol>
  <symbol id="i-users" viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></symbol>
  <symbol id="i-layers" viewBox="0 0 24 24"><path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/></symbol>
  <symbol id="i-list" viewBox="0 0 24 24"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></symbol>
  <symbol id="i-sliders" viewBox="0 0 24 24"><path d="M20 7h-9M14 17H5"/><circle cx="17" cy="17" r="3"/><circle cx="7" cy="7" r="3"/></symbol>
  <symbol id="i-refresh" viewBox="0 0 24 24"><path d="M21 12a9 9 0 0 0-9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M3 12a9 9 0 0 0 9 9 9.75 9.75 0 0 0 6.74-2.74L21 16"/><path d="M16 16h5v5"/></symbol>
  <symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>
  <symbol id="i-key" viewBox="0 0 24 24"><circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/></symbol>
  <symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></symbol>
  <symbol id="i-moon" viewBox="0 0 24 24"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></symbol>
  <symbol id="i-monitor" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/></symbol>
  <symbol id="i-logout" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></symbol>
  <symbol id="i-copy" viewBox="0 0 24 24"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path d="M20 6 9 17l-5-5"/></symbol>
  <symbol id="i-search" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></symbol>
  <symbol id="i-play" viewBox="0 0 24 24"><polygon points="6 3 20 12 6 21 6 3"/></symbol>
  <symbol id="i-edit" viewBox="0 0 24 24"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></symbol>
  <symbol id="i-trash" viewBox="0 0 24 24"><path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></symbol>
  <symbol id="i-zap" viewBox="0 0 24 24"><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></symbol>
  <symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></symbol>
  <symbol id="i-alert" viewBox="0 0 24 24"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4M12 17h.01"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M18 6 6 18M6 6l12 12"/></symbol>
  <symbol id="i-menu" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></symbol>
  <symbol id="i-eye" viewBox="0 0 24 24"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></symbol>
  <symbol id="i-eye-off" viewBox="0 0 24 24"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.53 13.53 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><path d="m2 2 20 20"/></symbol>
  <symbol id="i-terminal" viewBox="0 0 24 24"><path d="m4 17 6-6-6-6"/><path d="M12 19h8"/></symbol>
  <symbol id="i-activity" viewBox="0 0 24 24"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></symbol>
  <symbol id="i-external" viewBox="0 0 24 24"><path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></symbol>
  <symbol id="i-send" viewBox="0 0 24 24"><path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/></symbol>
  <symbol id="i-lock" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></symbol>
  <symbol id="i-server" viewBox="0 0 24 24"><rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><path d="M6 6h.01M6 18h.01"/></symbol>
  <symbol id="i-snow" viewBox="0 0 24 24"><path d="M2 12h20M12 2v20"/><path d="m20 16-4-4 4-4M4 8l4 4-4 4M16 4l-4 4-4-4M8 20l4-4 4 4"/></symbol>
  <symbol id="i-chev" viewBox="0 0 24 24"><path d="m9 18 6-6-6-6"/></symbol>
  <symbol id="i-sparkles" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10l-6.1 1.2L12 17l-1.9-5.8L4 10l6.1-1.2z"/><path d="M19 17v4M17 19h4"/></symbol>
  <symbol id="i-wallet" viewBox="0 0 24 24"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></symbol>
  <symbol id="i-link" viewBox="0 0 24 24"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></symbol>
  <symbol id="i-pie" viewBox="0 0 24 24"><path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/></symbol>
  <symbol id="i-unlock" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 9.9-1"/></symbol>
  <symbol id="i-power" viewBox="0 0 24 24"><path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.77.04"/></symbol>
  <symbol id="i-download" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/></symbol>
  <symbol id="i-logo" viewBox="0 0 20 20"><rect x="1" y="1" width="4" height="3.6" fill="#ffd800"/><rect x="15" y="1" width="4" height="3.6" fill="#ffd800"/><rect x="1" y="4.6" width="4" height="3.6" fill="#ffaf00"/><rect x="15" y="4.6" width="4" height="3.6" fill="#ffaf00"/><rect x="4.5" y="8.2" width="4" height="3.6" fill="#ff8205"/><rect x="11.5" y="8.2" width="4" height="3.6" fill="#ff8205"/><rect x="4.5" y="11.8" width="4" height="3.6" fill="#fa500f"/><rect x="11.5" y="11.8" width="4" height="3.6" fill="#fa500f"/><rect x="8" y="15.4" width="4" height="3.6" fill="#e10500"/></symbol>
</svg>

<!-- ============ Login Gate ============ -->
<div id="loginGate" class="login hidden">
  <section class="login-art">
    <div class="brand">
      <span class="logo"><svg><use href="#i-logo"/></svg></span>
      <span class="brand-name">Vibe Proxy<small>OpenAI-compatible gateway</small></span>
    </div>
    <div class="art-copy">
      <h1>一个入口，<br><em>调度整个 Vibe 凭据池</em></h1>
      <p>面向 OpenAI 兼容客户端的多账号反向代理，内置会话粘性路由、自动故障转移与双额度池守护。</p>
      <div class="art-feats">
        <div><svg class="i"><use href="#i-zap"/></svg>上游全程 SSE，本地多 choice 聚合</div>
        <div><svg class="i"><use href="#i-users"/></svg>多账号粘性路由 + 冷却自动转移</div>
        <div><svg class="i"><use href="#i-shield"/></svg>Budget Guard 监测 API 池异常扣费</div>
      </div>
      <div class="stripes"><i></i><i></i><i></i><i></i><i></i></div>
    </div>
    <div class="art-foot">PBKDF2 · SIGNED COOKIE · SAMESITE=LAX · CSRF GUARD</div>
  </section>
  <section class="login-panel">
    <div class="login-card">
      <div class="brand" style="margin-bottom:28px">
        <span class="logo"><svg><use href="#i-logo"/></svg></span>
        <span class="brand-name">Vibe Proxy<small>Console</small></span>
      </div>
      <h2>登录控制台</h2>
      <p class="sub">输入面板密码以管理凭据池、模型与运行设置。</p>
      <form id="loginForm">
        <input type="text" autocomplete="username" value="admin" tabindex="-1" aria-hidden="true" class="hidden">
        <div class="field">
          <label class="lbl" for="loginPass">面板密码</label>
          <div class="pw-wrap">
            <input id="loginPass" type="password" autocomplete="current-password" placeholder="输入面板密码" required>
            <button type="button" class="pw-toggle" data-toggle-pw="loginPass" title="显示/隐藏密码" aria-label="显示/隐藏密码"><svg class="i"><use href="#i-eye"/></svg></button>
          </div>
        </div>
        <div class="remember-row">
          <label class="remember-chk"><input id="loginRemember" type="checkbox" checked><span>保持登录状态（30 天，重启服务不失效）</span></label>
        </div>
        <div id="loginErr" class="err-text"></div>
        <button id="loginBtn" class="btn primary lg block" type="submit">登录<svg class="i"><use href="#i-chev"/></svg></button>
      </form>
      <div class="secure-note"><svg class="i"><use href="#i-lock"/></svg><span>签名 Cookie（HttpOnly + SameSite=Lax + CSRF 防护），与 OpenAI API 完全隔离；首次启动的初始密码会打印在服务日志中。</span></div>
    </div>
  </section>
</div>

<!-- ============ App Shell ============ -->
<div id="app" class="shell hidden">
  <aside class="sidebar" id="sidebar">
    <div class="side-top">
      <div class="brand">
        <span class="logo"><svg><use href="#i-logo"/></svg></span>
        <span class="brand-name">Vibe Proxy<small id="sideVer">vibe —</small></span>
      </div>
    </div>
    <nav class="nav" id="sideNav">
      <div class="nav-label">工作台</div>
      <button class="nav-btn active" data-view="overview"><svg class="i"><use href="#i-grid"/></svg>概览</button>
      <button class="nav-btn" data-view="accounts"><svg class="i"><use href="#i-users"/></svg>凭据池<span class="nav-badge" id="navAccCount">0</span></button>
      <button class="nav-btn" data-view="models"><svg class="i"><use href="#i-layers"/></svg>模型与调试<span class="nav-badge" id="navModelCount">0</span></button>
      <button class="nav-btn" data-view="logs"><svg class="i"><use href="#i-list"/></svg>请求日志<span class="nav-badge" id="navLogCount">0</span></button>
      <div class="nav-label">系统</div>
      <button class="nav-btn" data-view="settings"><svg class="i"><use href="#i-sliders"/></svg>设置与安全</button>
    </nav>
    <div class="side-foot">
      <div class="status-card">
        <div class="status-main ok" id="sideHealth"><span class="dot live"></span><span class="t">运行中</span></div>
        <div class="status-line"><span class="k">运行时长</span><span class="mono" id="sideUptime">—</span></div>
        <div class="status-line"><span class="k">可调度凭据</span><span class="mono" id="sideEligible">—</span></div>
      </div>
      <div class="side-actions">
        <div class="seg" id="themeSeg" role="radiogroup" aria-label="主题">
          <button data-theme-mode="light" title="浅色"><svg class="i sm"><use href="#i-sun"/></svg></button>
          <button data-theme-mode="system" title="跟随系统"><svg class="i sm"><use href="#i-monitor"/></svg></button>
          <button data-theme-mode="dark" title="深色"><svg class="i sm"><use href="#i-moon"/></svg></button>
        </div>
        <button class="icon-btn danger" id="btnLogout" title="退出登录"><svg class="i"><use href="#i-logout"/></svg></button>
      </div>
    </div>
  </aside>
  <div class="scrim" id="scrim"></div>

  <div class="main-wrap">
    <header class="topbar">
      <button class="icon-btn" id="btnMenu" title="菜单"><svg class="i"><use href="#i-menu"/></svg></button>
      <div class="crumbs"><span>Vibe Proxy</span><svg class="i"><use href="#i-chev"/></svg><b id="crumbTitle">概览</b></div>
      <span class="spacer"></span>
      <span class="sync-info"><svg class="i sm"><use href="#i-clock"/></svg><span class="t">同步于</span><span class="mono" id="syncTime">—</span></span>
      <button class="btn sm" id="btnSync" title="重新拉取状态"><svg class="i sm"><use href="#i-refresh"/></svg>同步</button>
    </header>

    <main class="main">
      <div id="globalAlertBanner" class="alert-banner hidden" role="alert"></div>
      <!-- ===== Overview ===== -->
      <section id="view-overview" class="view">
        <div class="page-head">
          <div>
            <h1>运行概览</h1>
            <p class="mono" id="ovUaLine">Loading…</p>
          </div>
          <div class="row">
            <button class="btn" id="btnOvRefresh"><svg class="i"><use href="#i-refresh"/></svg>刷新额度</button>
            <button class="btn brand" data-open-oauth="vibe"><svg class="i"><use href="#i-plus"/></svg>Vibe OAuth 登录</button>
          </div>
        </div>

        <div class="kpi-grid">
          <div class="kpi feature">
            <div class="kpi-top"><span class="kpi-label"><svg class="i"><use href="#i-wallet"/></svg>Vibe 额度池剩余</span><span class="pill brand">主扣费池</span></div>
            <div class="kpi-body">
              <div><div class="kpi-val" id="kpiVibeRem">—</div><div class="kpi-sub" id="kpiVibeSub">—</div></div>
              <div class="ring-wrap" id="kpiVibeRing"></div>
            </div>
          </div>
          <div class="kpi">
            <div class="kpi-top"><span class="kpi-label"><svg class="i"><use href="#i-shield"/></svg>API 额度池剩余</span><span id="kpiGuardBadge" class="pill ok">Budget Guard</span></div>
            <div class="kpi-body">
              <div><div class="kpi-val" id="kpiApiRem">—</div><div class="kpi-sub" id="kpiApiSub">—</div></div>
              <div class="ring-wrap" id="kpiApiRing"></div>
            </div>
          </div>
          <div class="kpi">
            <div class="kpi-top"><span class="kpi-label"><svg class="i"><use href="#i-users"/></svg>活跃凭据</span><span class="pill" id="kpiRoutePill">粘性路由</span></div>
            <div><div class="kpi-val" id="kpiAccs">—</div></div>
            <div><div class="segbar" id="kpiAccBar"></div><div class="legend" id="kpiAccSub"></div></div>
          </div>
          <div class="kpi">
            <div class="kpi-top"><span class="kpi-label"><svg class="i"><use href="#i-activity"/></svg>近期请求</span><span class="pill" id="kpiRatePill">—</span></div>
            <div><div class="kpi-val" id="kpiReqs">—</div><div class="kpi-sub" id="kpiLat">—</div></div>
            <div id="kpiSpark"></div>
          </div>
        </div>

        <div class="grid g-ov">
          <div class="card">
            <div class="card-head">
              <div><h3 class="card-title"><svg class="i"><use href="#i-activity"/></svg>请求活动</h3><div class="card-desc">最近 60 次请求的延迟分布，悬停查看详情</div></div>
              <button class="btn sm ghost" data-goto="logs">查看日志<svg class="i sm"><use href="#i-chev"/></svg></button>
            </div>
            <div class="card-body">
              <div class="chart-stats" id="actStats"></div>
              <div id="actChart"></div>
            </div>
          </div>
          <div class="card">
            <div class="card-head"><div><h3 class="card-title"><svg class="i"><use href="#i-pie"/></svg>状态与模型分布</h3><div class="card-desc">基于内存中近期日志</div></div></div>
            <div class="card-body" id="ovDist"></div>
          </div>
        </div>

        <div class="grid g-ov2">
          <div class="card">
            <div class="card-head">
              <div><h3 class="card-title"><svg class="i"><use href="#i-terminal"/></svg>快速接入</h3><div class="card-desc">任意 OpenAI 兼容客户端即可直连</div></div>
            </div>
            <div class="card-body">
              <div class="kv-strip">
                <div class="kv-box"><div><div class="k">Base URL</div><div class="v" id="ovBaseUrl"></div></div><button class="icon-btn" id="btnCopyBase" title="复制"><svg class="i"><use href="#i-copy"/></svg></button></div>
                <div class="kv-box"><div><div class="k">Proxy Key</div><div class="v" id="ovKeyMasked"></div><select id="ovKeySelect" class="ov-key-sel hidden" aria-label="选择接入 Proxy Key"></select></div><button class="icon-btn" id="btnCopyKey" title="复制"><svg class="i"><use href="#i-copy"/></svg></button></div>
              </div>
              <div class="code-wrap">
                <div class="code-bar">
                  <span class="dots"><i></i><i></i><i></i></span>
                  <div class="seg" id="snippetTabs">
                    <button class="active" data-snip="cpa">CPA YAML</button>
                    <button data-snip="curl">cURL</button>
                    <button data-snip="python">Python</button>
                  </div>
                  <span class="spacer"></span>
                  <button class="icon-btn" id="btnCopySnip" title="复制代码"><svg class="i"><use href="#i-copy"/></svg></button>
                </div>
                <pre class="code" id="snippetPre"></pre>
              </div>
            </div>
          </div>
          <div class="card">
            <div class="card-head">
              <div><h3 class="card-title"><svg class="i"><use href="#i-users"/></svg>凭据速览</h3><div class="card-desc">按路由优先级排序 · Vibe 池剩余</div></div>
              <button class="btn sm ghost" data-goto="accounts">管理<svg class="i sm"><use href="#i-chev"/></svg></button>
            </div>
            <div id="ovAccList"></div>
          </div>
        </div>
      </section>

      <!-- ===== Accounts ===== -->
      <section id="view-accounts" class="view hidden">
        <div class="page-head">
          <div>
            <h1>凭据池</h1>
            <p>多账号按优先级粘性路由，冷却自动故障转移，并持续巡检 Vibe / API 双额度池。</p>
          </div>
          <div class="row">
            <button class="btn" id="btnAccRefresh"><svg class="i"><use href="#i-refresh"/></svg>刷新全部</button>
            <button class="btn" id="btnOpenManualKey"><svg class="i"><use href="#i-key"/></svg>导入 Key</button>
            <button class="btn" data-open-oauth="oidc"><svg class="i"><use href="#i-link"/></svg>OIDC Device<span class="pill warn" style="height:18px;font-size:10.5px">实验</span></button>
            <button class="btn brand" data-open-oauth="vibe"><svg class="i"><use href="#i-plus"/></svg>Vibe OAuth 登录</button>
          </div>
        </div>
        <div class="toolbar">
          <label class="search"><svg class="i"><use href="#i-search"/></svg><input id="accSearch" type="search" placeholder="搜索备注、尾号、Plan…"><kbd>/</kbd></label>
          <div class="seg" id="accFilterTabs">
            <button class="active" data-af="all">全部 <span class="cnt" id="afAll">0</span></button>
            <button data-af="on">启用 <span class="cnt" id="afOn">0</span></button>
            <button data-af="off">停用 <span class="cnt" id="afOff">0</span></button>
            <button data-af="issue">异常 <span class="cnt" id="afIssue">0</span></button>
          </div>
          <span class="spacer"></span>
          <span class="muted" id="accFilterInfo" style="font-size:12px"></span>
        </div>
        <div class="acc-grid" id="accList"></div>
      </section>

      <!-- ===== Models ===== -->
      <section id="view-models" class="view hidden">
        <div class="page-head">
          <div>
            <h1>模型与调试</h1>
            <p>自动合并 Vibe Catalog 与标准模型目录，可指定凭据与模型走完整 Vibe 协议实测。</p>
          </div>
          <button class="btn" id="btnRefreshModels"><svg class="i"><use href="#i-refresh"/></svg>刷新模型目录</button>
        </div>
        <div class="grid g-models">
          <div class="card">
            <div class="card-head">
              <label class="search" style="flex:1;min-width:200px"><svg class="i"><use href="#i-search"/></svg><input id="modelSearch" type="search" placeholder="搜索模型 ID 或别名…"><kbd>/</kbd></label>
              <div class="seg" id="modelSourceTabs">
                <button class="active" data-msrc="all">全部</button>
                <button data-msrc="vibe-catalog">Vibe Catalog</button>
                <button data-msrc="other">标准</button>
              </div>
            </div>
            <div class="model-list" id="modelList"></div>
          </div>

          <div class="card pg">
            <div class="card-head">
              <div><h3 class="card-title"><svg class="i"><use href="#i-sparkles"/></svg>在线调试</h3><div class="card-desc">走完整 Vibe 协议的连通性测试</div></div>
              <span class="pill ok" id="pgStatusPill"><span class="dot"></span>就绪</span>
            </div>
            <div class="card-body">
              <form id="pgForm">
                <div class="field">
                  <label class="lbl" for="pgModel">模型</label>
                  <select id="pgModel"></select>
                </div>
                <div class="pg-row">
                  <div class="field">
                    <label class="lbl" for="pgAccount">路由凭据</label>
                    <select id="pgAccount"><option value="">自动调度（粘性路由）</option></select>
                  </div>
                  <div class="field">
                    <label class="lbl" for="pgEffort">Reasoning</label>
                    <select id="pgEffort">
                      <option value="">默认</option>
                      <option value="none">none</option>
                      <option value="low">low</option>
                      <option value="medium">medium</option>
                      <option value="high">high</option>
                    </select>
                  </div>
                  <div class="field">
                    <label class="lbl" for="pgMaxTok">Max tokens</label>
                    <input id="pgMaxTok" type="number" min="16" max="1024" value="180">
                  </div>
                </div>
                <div class="field">
                  <label class="lbl" for="pgPrompt">提示词</label>
                  <textarea id="pgPrompt" rows="3">用一句话确认你是哪个模型，并计算 17 * 23。</textarea>
                </div>
                <div class="pg-actions">
                  <div class="row" style="gap:12px">
                    <label class="pg-stream-chk"><input id="pgStream" type="checkbox" checked><span>流式输出</span></label>
                    <span class="muted" style="font-size:11.5px"><kbd>Ctrl</kbd> + <kbd>Enter</kbd> 发送</span>
                  </div>
                  <button type="submit" class="btn primary" id="pgRunBtn"><svg class="i"><use href="#i-send"/></svg>发送测试</button>
                </div>
              </form>
              <div class="pg-meta" id="pgMeta"></div>
              <details id="pgThinkWrap" class="think hidden">
                <summary><svg class="i sm"><use href="#i-sparkles"/></svg>思考过程 · reasoning_content</summary>
                <div id="pgThinkText"></div>
              </details>
              <div class="pg-out placeholder" id="pgOutput">发送测试请求以验证模型返回与扣费池状态</div>
            </div>
          </div>
        </div>
      </section>

      <!-- ===== Logs ===== -->
      <section id="view-logs" class="view hidden">
        <div class="page-head">
          <div>
            <h1>请求日志</h1>
            <p>内存中保留最近的请求记录，点击任意一行查看 Token 细分与完整错误。</p>
          </div>
          <div class="row">
            <select id="selAutoRefresh" class="auto-ref-sel" title="自动刷新间隔（切后台自动暂停）" aria-label="自动刷新间隔">
              <option value="0">自动刷新：关</option>
              <option value="5">每 5 秒刷新</option>
              <option value="15">每 15 秒刷新</option>
              <option value="30">每 30 秒刷新</option>
            </select>
            <button class="btn" id="btnLogRefresh"><svg class="i"><use href="#i-refresh"/></svg>刷新</button>
            <button class="btn danger" id="btnClearLogs"><svg class="i"><use href="#i-trash"/></svg>清空</button>
          </div>
        </div>
        <div class="card">
          <div class="card-head">
            <label class="search" style="width:280px;max-width:100%"><svg class="i"><use href="#i-search"/></svg><input id="logSearch" type="search" placeholder="筛选模型、凭据、错误信息…"><kbd>/</kbd></label>
            <select id="logAccFilter" style="width:auto;min-width:124px;max-width:185px" aria-label="按凭据筛选"><option value="">全部凭据</option></select>
            <div class="seg" id="logFilterTabs">
              <button class="active" data-lf="all">全部</button>
              <button data-lf="ok">成功 2xx</button>
              <button data-lf="err">异常</button>
            </div>
            <span class="spacer"></span>
            <span class="muted mono" id="logCountInfo" style="font-size:12px"></span>
            <button class="icon-btn" id="btnExportLogs" title="导出当前筛选日志 (JSON)"><svg class="i"><use href="#i-download"/></svg></button>
          </div>
          <div class="tbl-wrap">
            <table>
              <thead>
                <tr><th>时间</th><th>状态</th><th>模型</th><th>凭据</th><th>模式</th><th class="r">Tokens</th><th class="r">耗时</th></tr>
              </thead>
              <tbody id="logBody"></tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- ===== Settings ===== -->
      <section id="view-settings" class="view hidden">
        <div class="page-head">
          <div>
            <h1>设置与安全</h1>
            <p>实时管理 Budget Guard、Proxy API Key 与面板密码，所有修改原子写盘（0600）。</p>
          </div>
        </div>
        <div class="grid g-set">
          <div class="stack">
            <div class="card">
              <div class="card-head"><div><h3 class="card-title"><svg class="i"><use href="#i-shield"/></svg>Budget Guard 与后台轮询</h3><div class="card-desc">防止请求误扣 API 额度池</div></div></div>
              <div class="card-body">
                <div class="set-row">
                  <div><strong>启用 Budget Guard</strong><div class="d">定期与请求后复检 /v1/billing/budget，监测 api_budget 异常增长</div></div>
                  <label class="switch"><input type="checkbox" id="setGuardEn"><span></span></label>
                </div>
                <div class="set-row">
                  <div><strong>触发告警时自动熔断</strong><div class="d">强烈建议开启：发现误扣 api_budget 立即暂停该账号路由止损</div></div>
                  <label class="switch"><input type="checkbox" id="setGuardPause"><span></span></label>
                </div>
                <div class="set-row">
                  <div><strong>允许 PAYG 超额继续路由</strong><div class="d">默认关闭：Vibe 月度池耗尽（≥99.9%）即停止调度；开启后允许已开通 PAYG 的账号按量续用</div></div>
                  <label class="switch"><input type="checkbox" id="setAllowPayg"><span></span></label>
                </div>
                <div class="field" style="margin-top:16px">
                  <label class="lbl" for="setRoutingStrategy">多账号路由策略</label>
                  <select id="setRoutingStrategy">
                    <option value="sticky_priority">粘性 + 优先级（默认 · 保持 Prompt Cache）</option>
                    <option value="most_vibe_budget">Vibe 剩余额度优先（自动消耗余额最多的账号）</option>
                    <option value="round_robin">轮询均衡（同优先级账号均匀分摊）</option>
                  </select>
                </div>
                <div class="fields-2" style="margin-top:14px">
                  <div class="field" style="margin:0">
                    <label class="lbl" for="setPollInt">额度巡检间隔</label>
                    <input id="setPollInt" type="number" min="30" max="3600">
                    <div class="hint">秒 · 30 – 3600</div>
                  </div>
                  <div class="field" style="margin:0">
                    <label class="lbl" for="setModelTtl">模型缓存 TTL</label>
                    <input id="setModelTtl" type="number" min="60" max="86400">
                    <div class="hint">秒 · 60 – 86400</div>
                  </div>
                </div>
                <div class="row" style="justify-content:flex-end;margin-top:18px">
                  <button class="btn primary" id="btnSaveSettings"><svg class="i"><use href="#i-check"/></svg>保存运行配置</button>
                </div>
              </div>
            </div>

            <div class="card">
              <div class="card-head"><div><h3 class="card-title"><svg class="i"><use href="#i-lock"/></svg>密码与会话安全</h3><div class="card-desc">更新密码或注销设备后，其他浏览器的持久化 Cookie 立即作废</div></div></div>
              <div class="card-body">
                <form id="pwdForm">
                  <input type="text" autocomplete="username" id="pwdUserHint" class="hidden" tabindex="-1" aria-hidden="true">
                  <div class="field">
                    <label class="lbl" for="oldPwd">当前密码</label>
                    <div class="pw-wrap">
                      <input id="oldPwd" type="password" autocomplete="current-password" required>
                      <button type="button" class="pw-toggle" data-toggle-pw="oldPwd" title="显示/隐藏" aria-label="显示/隐藏"><svg class="i"><use href="#i-eye"/></svg></button>
                    </div>
                  </div>
                  <div class="fields-2">
                    <div class="field">
                      <label class="lbl" for="newPwd">新密码</label>
                      <div class="pw-wrap">
                        <input id="newPwd" type="password" autocomplete="new-password" minlength="8" required placeholder="至少 8 位">
                        <button type="button" class="pw-toggle" data-toggle-pw="newPwd" title="显示/隐藏" aria-label="显示/隐藏"><svg class="i"><use href="#i-eye"/></svg></button>
                      </div>
                    </div>
                    <div class="field">
                      <label class="lbl" for="newPwd2">确认新密码</label>
                      <div class="pw-wrap">
                        <input id="newPwd2" type="password" autocomplete="new-password" minlength="8" required>
                        <button type="button" class="pw-toggle" data-toggle-pw="newPwd2" title="显示/隐藏" aria-label="显示/隐藏"><svg class="i"><use href="#i-eye"/></svg></button>
                      </div>
                    </div>
                  </div>
                  <div id="pwdErr" class="err-text"></div>
                  <div class="row" style="justify-content:flex-end">
                    <button type="submit" class="btn primary" id="pwdSubmitBtn"><svg class="i"><use href="#i-key"/></svg>更新密码</button>
                  </div>
                </form>
                <div class="session-foot">
                  <div><strong style="font-size:13px">多设备会话控制</strong><div class="d">立即吊销除当前浏览器外的所有持久化登录 Cookie</div></div>
                  <button type="button" class="btn sm danger" id="btnRevokeAllSessions"><svg class="i sm"><use href="#i-logout"/></svg>注销其他设备</button>
                </div>
              </div>
            </div>
          </div>

          <div class="stack">
            <div class="card">
              <div class="card-head">
                <div><h3 class="card-title"><svg class="i"><use href="#i-key"/></svg>Proxy API Keys</h3><div class="card-desc">客户端调用 /v1/* 使用的密钥，支持随机生成或自定义</div></div>
                <button class="btn sm primary" id="btnGenProxyKey"><svg class="i sm"><use href="#i-plus"/></svg>生成新 Key</button>
              </div>
              <div class="card-body">
                <div id="proxyKeyList"></div>
                <form id="customKeyForm" class="key-add-form">
                  <div class="pw-wrap">
                    <input id="customProxyKeyInput" type="password" placeholder="手动输入自定义 Key（至少 12 位）" autocomplete="off" minlength="12" required>
                    <button type="button" class="pw-toggle" data-toggle-pw="customProxyKeyInput" title="显示/隐藏" aria-label="显示/隐藏"><svg class="i"><use href="#i-eye"/></svg></button>
                  </div>
                  <button type="submit" class="btn" id="btnAddCustomKey"><svg class="i"><use href="#i-plus"/></svg>添加</button>
                </form>
              </div>
            </div>

            <div class="card">
              <div class="card-head"><div><h3 class="card-title"><svg class="i"><use href="#i-server"/></svg>运行环境</h3></div></div>
              <div class="card-body"><div class="env-list" id="envInfoBox"></div></div>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>
</div>

<!-- ============ Dialog: OAuth ============ -->
<dialog id="oauthDialog">
  <div class="dlg-head">
    <div class="dlg-ic brand"><svg class="i lg"><use href="#i-link"/></svg></div>
    <div><h3 id="oauthDlgTitle">Vibe OAuth 登录</h3><p id="oauthDlgSub">免回调端口：生成授权链接后在浏览器确认即可自动入库。</p></div>
    <button type="button" class="icon-btn" data-close-dlg="oauthDialog" title="关闭"><svg class="i"><use href="#i-x"/></svg></button>
  </div>
  <form id="oauthStartForm">
    <div class="dlg-body">
      <ol class="steps">
        <li>生成官方授权链接（将自动在新标签页打开）</li>
        <li>在浏览器中登录并确认授权</li>
        <li>面板自动轮询，完成后凭据即刻入库</li>
      </ol>
      <div class="field">
        <label class="lbl" for="oauthLabel">账号备注（可选）</label>
        <input id="oauthLabel" type="text" maxlength="80" placeholder="例如：主号 / 备用号 #2">
      </div>
    </div>
    <div class="dlg-foot">
      <button type="button" class="btn" data-close-dlg="oauthDialog">取消</button>
      <button type="submit" class="btn brand" id="btnGenOAuthLink"><svg class="i"><use href="#i-external"/></svg>生成授权链接</button>
    </div>
  </form>
  <div id="oauthActiveBox" class="hidden">
    <div class="dlg-body">
      <div class="oauth-box">
        <div class="oauth-state">
          <span class="pill warn" id="oauthPollBadge"><span class="dot live"></span>等待授权…</span>
        </div>
        <div id="oauthCodeWrap" class="hidden" style="margin-bottom:12px">
          <div class="muted" style="font-size:11.5px;margin-bottom:2px">设备码（若页面未自动填写请手动输入）</div>
          <div class="row" style="justify-content:space-between">
            <span class="device-code" id="oauthCodeText"></span>
            <button type="button" class="btn sm" id="btnCopyOAuthCode"><svg class="i sm"><use href="#i-copy"/></svg>复制</button>
          </div>
        </div>
        <div class="oauth-url"><a id="oauthUrlA" href="#" target="_blank" rel="noopener noreferrer"></a></div>
        <div class="row">
          <button type="button" class="btn sm brand" id="btnOpenOAuthUrl"><svg class="i sm"><use href="#i-external"/></svg>打开授权页</button>
          <button type="button" class="btn sm" id="btnCopyOAuthUrl"><svg class="i sm"><use href="#i-copy"/></svg>复制链接</button>
        </div>
      </div>
      <div id="oauthDlgErr" class="err-text"></div>
    </div>
    <div class="dlg-foot" style="padding-top:0">
      <button type="button" class="btn" data-close-dlg="oauthDialog">关闭窗口</button>
    </div>
  </div>
</dialog>

<!-- ============ Dialog: Manual Key ============ -->
<dialog id="manualKeyDialog">
  <form id="manualKeyForm">
    <div class="dlg-head">
      <div class="dlg-ic"><svg class="i lg"><use href="#i-key"/></svg></div>
      <div><h3>导入上游 API Key</h3><p>导入后自动查询账号信息与双额度池状态。</p></div>
      <button type="button" class="icon-btn" data-close-dlg="manualKeyDialog" title="关闭"><svg class="i"><use href="#i-x"/></svg></button>
    </div>
    <div class="dlg-body">
      <div class="field">
        <label class="lbl" for="mkKey">上游 API Key</label>
        <div class="pw-wrap">
          <input id="mkKey" type="password" placeholder="粘贴 API Key" autocomplete="off" required>
          <button type="button" class="pw-toggle" data-toggle-pw="mkKey" title="显示/隐藏" aria-label="显示/隐藏"><svg class="i"><use href="#i-eye"/></svg></button>
        </div>
      </div>
      <div class="fields-2">
        <div class="field"><label class="lbl" for="mkLabel">备注名称</label><input id="mkLabel" type="text" maxlength="80" placeholder="可选"></div>
        <div class="field"><label class="lbl" for="mkPrio">优先级</label><input id="mkPrio" type="number" value="10"></div>
      </div>
      <div id="mkErr" class="err-text"></div>
    </div>
    <div class="dlg-foot">
      <button type="button" class="btn" data-close-dlg="manualKeyDialog">取消</button>
      <button type="submit" class="btn primary" id="mkSubmitBtn"><svg class="i"><use href="#i-check"/></svg>导入并校验</button>
    </div>
  </form>
</dialog>

<!-- ============ Dialog: Edit Account ============ -->
<dialog id="editAccDialog">
  <form id="editAccForm">
    <div class="dlg-head">
      <div class="dlg-ic"><svg class="i lg"><use href="#i-edit"/></svg></div>
      <div><h3>编辑凭据</h3><p id="editAccSub">调整备注与路由优先级</p></div>
      <button type="button" class="icon-btn" data-close-dlg="editAccDialog" title="关闭"><svg class="i"><use href="#i-x"/></svg></button>
    </div>
    <div class="dlg-body">
      <input type="hidden" id="editAccId">
      <div class="field"><label class="lbl" for="editAccLabel">备注名称</label><input id="editAccLabel" type="text" maxlength="80" required></div>
      <div class="field"><label class="lbl" for="editAccPrio">路由优先级</label><input id="editAccPrio" type="number" required><div class="hint">数值越大越优先被调度</div></div>
      <div id="editAccErr" class="err-text"></div>
    </div>
    <div class="dlg-foot">
      <button type="button" class="btn sm ghost" id="btnResetAccStats" style="margin-right:auto"><svg class="i sm"><use href="#i-refresh"/></svg>重置统计计数</button>
      <button type="button" class="btn" data-close-dlg="editAccDialog">取消</button>
      <button type="submit" class="btn primary" id="editAccSubmitBtn"><svg class="i"><use href="#i-check"/></svg>保存</button>
    </div>
  </form>
</dialog>

<!-- ============ Drawer: Log Detail ============ -->
<dialog id="logDetailDialog" class="drawer">
  <div class="dlg-head">
    <div class="dlg-ic" id="logDetailIc"><svg class="i lg"><use href="#i-list"/></svg></div>
    <div><h3 id="logDetailTitle">请求详情</h3><p id="logDetailSub" class="mono"></p></div>
    <button type="button" class="icon-btn" data-close-dlg="logDetailDialog" title="关闭"><svg class="i"><use href="#i-x"/></svg></button>
  </div>
  <div class="dlg-body" id="logDetailBody" tabindex="-1" autofocus style="outline:none"></div>
</dialog>

<!-- ============ Dialog: Confirm ============ -->
<dialog id="confirmDialog">
  <div class="dlg-head">
    <div class="dlg-ic danger"><svg class="i lg"><use href="#i-alert"/></svg></div>
    <div><h3 id="confirmTitle">确认操作</h3><p id="confirmMsg"></p></div>
  </div>
  <div class="dlg-foot" style="padding-top:18px">
    <button type="button" class="btn" data-close-dlg="confirmDialog">取消</button>
    <button type="button" class="btn danger" id="confirmOkBtn">确认</button>
  </div>
</dialog>

<div id="toasts" aria-live="polite"></div>

<script nonce="__CSP_NONCE__">
const ADMIN_BASE = __ADMIN_PATH_JSON__;
const $ = (id) => document.getElementById(id);
const VIEWS = ["overview", "accounts", "models", "logs", "settings"];
const VIEW_TITLES = { overview: "概览", accounts: "凭据池", models: "模型与调试", logs: "请求日志", settings: "设置与安全" };

let state = {};
let activeView = "overview";
let activeSnip = "cpa";
let modelSourceFilter = "all";
let accFilter = "all";
let logStatusFilter = "all";
let oauthMode = "vibe";
let currentOAuthUrl = "";
let currentOAuthCode = "";
let oauthTimer = null;
let activeOAuthSessionId = null;
let autoRefreshTimer = null;
let confirmCallback = null;
let revealedKeyValues = new Map();
let loggedIn = false;
let selectedKeyIdx = 0;
let pgAbortCtrl = null;
let loadAllInFlight = null;
const ROUTING_LABELS = {
  sticky_priority: "粘性路由",
  most_vibe_budget: "余额优先",
  round_robin: "轮询均衡"
};

/* ---------------- Utilities ---------------- */
const ic = (name, cls = "") => `<svg class="i ${cls}"><use href="#i-${name}"/></svg>`;

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function fmtUptime(s) {
  s = Number(s || 0);
  const d = Math.floor(s / 86400), h = Math.floor((s % 86400) / 3600), m = Math.floor((s % 3600) / 60);
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m`;
}
function maskKey(k) {
  if (!k || k.length < 12) return "••••";
  return k.slice(0, 10) + "••••" + k.slice(-4);
}
function fmtNum(n) {
  if (n === null || n === undefined || n === "") return "—";
  return Number(n).toLocaleString("en-US");
}
function fmtMoney(n, digits = 2) { return Number(n || 0).toFixed(digits); }
function fmtMs(ms) {
  ms = Number(ms || 0);
  return ms >= 10000 ? (ms / 1000).toFixed(1) + "s" : ms + "ms";
}
function relTime(epochSec) {
  if (!epochSec) return "—";
  const diff = Math.max(0, Date.now() / 1000 - Number(epochSec));
  if (diff < 45) return "刚刚";
  if (diff < 3600) return Math.round(diff / 60) + " 分钟前";
  if (diff < 86400) return Math.round(diff / 3600) + " 小时前";
  return Math.round(diff / 86400) + " 天前";
}
function parseLogTime(t) {
  if (!t) return null;
  const d = new Date(String(t).replace(" UTC", "Z").replace(" ", "T"));
  return isNaN(d) ? null : d;
}
function hueOf(s) {
  let h = 0;
  for (const ch of String(s || "")) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return [18, 28, 38, 150, 170, 200, 220, 260, 290, 330][h % 10];
}
function initialOf(s) {
  const t = String(s || "?").trim();
  return esc((t[0] || "?").toUpperCase());
}
function isOk(l) { return l.status >= 200 && l.status < 300; }
function statusCls(st) { return st >= 200 && st < 300 ? "s-ok" : st === 499 ? "s-warn" : "s-err"; }

function hl(code) {
  const re = /("(?:[^"\\\n]|\\.)*"|'[^'\n]*')|(^[ \t]*-?[ \t]*[A-Za-z_][\w-]*(?=:))|\b(from|import|print|curl)\b|( -{1,2}[A-Za-z][\w-]*)/gm;
  let out = "", last = 0, m;
  while ((m = re.exec(code))) {
    out += esc(code.slice(last, m.index));
    const cls = m[1] ? "s" : m[2] ? "k" : m[3] ? "kw" : "f";
    out += `<span class="t-${cls}">${esc(m[0])}</span>`;
    last = re.lastIndex;
  }
  return out + esc(code.slice(last));
}

/* ---------------- Theme ---------------- */
const mql = window.matchMedia("(prefers-color-scheme: dark)");
function themeMode() { return localStorage.getItem("vp_theme") || "system"; }
function applyTheme() {
  const mode = themeMode();
  const dark = mode === "dark" || (mode === "system" && mql.matches);
  if (dark) document.documentElement.setAttribute("data-theme", "dark");
  else document.documentElement.removeAttribute("data-theme");
  document.querySelectorAll("#themeSeg button").forEach(b => b.classList.toggle("active", b.dataset.themeMode === mode));
}
applyTheme();
mql.addEventListener("change", () => { if (themeMode() === "system") applyTheme(); });

/* ---------------- Toast ---------------- */
function toast(msg, type) {
  if (!type) type = /失败|错误|异常|无法/.test(msg) ? "err" : /成功|已|完成/.test(msg) ? "ok" : "info";
  const el = document.createElement("div");
  el.className = "toast " + type;
  const icon = type === "ok" ? "check" : type === "err" ? "x" : "zap";
  el.innerHTML = `<span class="ti">${ic(icon)}</span><span>${esc(msg)}</span>`;
  $("toasts").appendChild(el);
  const all = $("toasts").children;
  while (all.length > 4) all[0].remove();
  setTimeout(() => { el.classList.add("out"); setTimeout(() => el.remove(), 220); }, 2800);
}

function stopOAuthPoll() {
  activeOAuthSessionId = null;
  if (oauthTimer) { clearTimeout(oauthTimer); oauthTimer = null; }
}
function stopAutoRefresh() { if (autoRefreshTimer) { clearTimeout(autoRefreshTimer); autoRefreshTimer = null; } }
function savedAutoRefreshSec() {
  const v = Number(localStorage.getItem("vp_auto_refresh") || "0");
  return [0, 5, 15, 30].includes(v) ? v : 0;
}
function applyAutoRefresh() {
  stopAutoRefresh();
  const sec = savedAutoRefreshSec();
  if ($("selAutoRefresh")) $("selAutoRefresh").value = String(sec);
  if (loggedIn && sec > 0 && !document.hidden) {
    autoRefreshTimer = setTimeout(async () => {
      autoRefreshTimer = null;
      if (!loggedIn || document.hidden || savedAutoRefreshSec() <= 0) return;
      await loadAll(true);
      applyAutoRefresh();
    }, sec * 1000);
  }
}

function syncSelectOptions(el, items, preferredVal) {
  if (!el) return;
  const sig = items.map(([v, t]) => `${v}\u0000${t}`).join("\u0001");
  const cur = preferredVal !== undefined ? String(preferredVal) : el.value;
  if (el.dataset.optSig !== sig) {
    el.innerHTML = items.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join("");
    el.dataset.optSig = sig;
  }
  if (cur !== "" && items.some(([v]) => String(v) === cur)) {
    if (el.value !== cur) el.value = cur;
  } else if (items.length && !items.some(([v]) => String(v) === el.value)) {
    el.value = String(items[0][0]);
  }
}

async function copyText(text) {
  if (!text) return;
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      toast("已复制到剪贴板", "ok");
      return;
    }
  } catch {}
  try {
    const ta = document.createElement("textarea");
    ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    toast(ok ? "已复制到剪贴板" : "复制失败，请手动复制", ok ? "ok" : "err");
  } catch {
    toast("复制失败，请手动复制", "err");
  }
}

function setBusy(btn, busy) {
  if (!btn) return;
  btn.disabled = busy;
  btn.classList.toggle("loading", busy);
}

function openConfirm(title, msg, onOk, okText = "确认") {
  $("confirmTitle").textContent = title;
  $("confirmMsg").textContent = msg;
  $("confirmOkBtn").textContent = okText;
  confirmCallback = onOk;
  $("confirmDialog").showModal();
}

/* ---------------- Routing ---------------- */
function switchView(view, push = true) {
  if (!VIEWS.includes(view)) view = "overview";
  activeView = view;
  document.querySelectorAll(".view").forEach(v => v.classList.add("hidden"));
  const target = $("view-" + view);
  if (target) { target.classList.remove("hidden"); target.style.animation = "none"; void target.offsetWidth; target.style.animation = ""; }
  document.querySelectorAll("#sideNav .nav-btn").forEach(b => b.classList.toggle("active", b.dataset.view === view));
  $("crumbTitle").textContent = VIEW_TITLES[view];
  document.title = `${VIEW_TITLES[view]} · Vibe Proxy`;
  $("app").classList.remove("nav-open");
  if (push && location.hash !== "#" + view) history.replaceState(null, "", "#" + view);
  window.scrollTo({ top: 0 });
}

function showLogin() {
  loggedIn = false;
  revealedKeyValues.clear();
  stopOAuthPoll();
  stopAutoRefresh();
  if (pgAbortCtrl) { pgAbortCtrl.abort(); pgAbortCtrl = null; }
  $("loginGate").classList.remove("hidden");
  $("app").classList.add("hidden");
  document.title = "登录 · Vibe Proxy";
  setTimeout(() => $("loginPass").focus(), 30);
}

async function api(sub, opts = {}) {
  const r = await fetch(ADMIN_BASE + sub, {
    credentials: "same-origin",
    ...opts,
    headers: { "Content-Type": "application/json", ...(opts.headers || {}) }
  });
  if (r.status === 401) { showLogin(); throw new Error("unauthorized"); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.error || ("HTTP " + r.status));
  return d;
}

/* ---------------- Calculations ---------------- */
function poolCalc(b) {
  if (!b || b.initial_budget == null || b.initial_budget === "") return null;
  const limit = Number(b.initial_budget);
  if (!Number.isFinite(limit) || limit < 0) return null;
  const pct = Math.max(0, Math.min(100, Number(b.usage_percentage || 0)));
  const used = limit * pct / 100;
  const rem = Math.max(0, limit - used);
  const remPct = limit > 0 ? (100 - pct) : 0;
  return { pct, limit, used, rem, remPct, cur: b.currency || "EUR", reset: (b.reset_at || "").slice(0, 10) };
}
function levelCls(remPct) { return remPct <= 10 ? "low" : remPct <= 30 ? "warn" : ""; }
function accExhausted(a) {
  if (typeof a.vibe_exhausted === "boolean") return a.vibe_exhausted;
  const vb = a.vibe_budget;
  return !!(vb && typeof vb.usage_percentage === "number" && vb.usage_percentage >= 99.9);
}
function accExhaustedBlocked(a) {
  const payg = typeof a.payg_enabled === "boolean" ? a.payg_enabled : !!(a.vibe_budget && a.vibe_budget.payg_enabled);
  return accExhausted(a) && !(state.allow_payg_overage && payg);
}
function accEligible(a) {
  return typeof a.eligible === "boolean" ? a.eligible : (a.enabled && !(a.cooldown_remaining_s > 0) && !a.budget_guard_tripped && !accExhaustedBlocked(a));
}
function accIssue(a) { return a.cooldown_remaining_s > 0 || a.budget_guard_tripped || accExhaustedBlocked(a) || (a.type === "oidc" && a.oidc_api_supported === false); }

function ring(pct, cls) {
  const r = 25, c = 2 * Math.PI * r;
  const p = Math.max(0, Math.min(100, Number(pct) || 0));
  const off = c * (1 - p / 100);
  return `<svg class="ring ${cls}" viewBox="0 0 62 62"><circle class="ring-track" cx="31" cy="31" r="${r}"/><circle class="ring-val" cx="31" cy="31" r="${r}" stroke-dasharray="${c.toFixed(2)}" stroke-dashoffset="${off.toFixed(2)}"/></svg><div class="ring-txt">${Math.round(p)}%</div>`;
}

function sparkline(vals) {
  if (vals.length < 2) return `<div class="kpi-sub" style="margin:0">暂无足够数据绘制趋势</div>`;
  const w = 200, h = 34, max = Math.max(...vals, 1);
  const pts = vals.map((v, i) => [(i / (vals.length - 1)) * w, h - 3 - (v / max) * (h - 6)]);
  const line = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><path class="area" d="${line} L${w} ${h} L0 ${h} Z"/><path class="line" d="${line}"/></svg>`;
}

/* ---------------- Render: shared ---------------- */
function renderPool(title, b, kind) {
  const p = poolCalc(b);
  if (!p) return `<div class="pool ${kind}"><div class="pool-top"><span>${title}</span></div><div class="pool-empty">暂未获取额度</div></div>`;
  const lv = levelCls(p.remPct);
  return `<div class="pool ${kind}">
    <div class="pool-top"><span>${title}</span><span class="mono">${p.remPct.toFixed(1)}%</span></div>
    <div class="pool-val"><b>${fmtMoney(p.rem)}</b>/ ${fmtMoney(p.limit, 1)} ${esc(p.cur)}</div>
    <div class="meter"><i class="${lv || (kind === "vibe" ? "brand" : "")}" style="width:${p.remPct}%"></i></div>
    <div class="pool-foot"><span title="${p.pct.toFixed(4)}%">已用 ${p.used.toFixed(3)}</span><span>重置 ${esc(p.reset || "—")}</span></div>
  </div>`;
}

function renderAccountCard(a) {
  const aid = esc(a.id);
  const exhausted = accExhausted(a);
  const exhaustedBlocked = accExhaustedBlocked(a);
  const badges = [
    a.plan_type ? `<span class="pill brand">${esc(a.plan_type)} · ${esc(a.plan_name || "INDIVIDUAL")}</span>` : "",
    `<span class="pill">${a.type === "oidc" ? "OIDC Device" : "Vibe PKCE"}</span>`,
    !a.enabled ? `<span class="pill">${ic("power")}已停用</span>` : accEligible(a) ? `<span class="pill ok"><span class="dot"></span>可调度</span>` : "",
    exhaustedBlocked ? `<span class="pill err">${ic("wallet")}额度已尽</span>` : (exhausted ? `<span class="pill warn">${ic("wallet")}PAYG 超额中</span>` : ""),
    a.cooldown_remaining_s > 0 ? `<span class="pill warn" title="${esc(a.cooldown_reason || "")}">${ic("snow")}冷却 ${a.cooldown_remaining_s}s</span>` : "",
    a.budget_guard_tripped ? `<span class="pill err">${ic("alert")}${esc(a.budget_guard_note || "API 池异常")}</span>` : "",
    a.type === "oidc" && a.oidc_api_supported === false ? `<span class="pill warn">上游暂未放行 OIDC</span>` : ""
  ].filter(Boolean).join("");
  const cls = ["acc", a.enabled ? "" : "off", a.budget_guard_tripped ? "alert" : ""].join(" ");
  return `<article class="${cls}">
    <header class="acc-head">
      <div class="avatar" style="--h:${hueOf(a.label || a.id)}">${initialOf(a.label)}</div>
      <div class="acc-id">
        <div class="acc-name"><span>${esc(a.label)}</span><span class="prio" title="路由优先级">P${a.priority}</span></div>
        <div class="acc-sub">${esc(a.masked)}</div>
      </div>
      <button class="switch-btn ${a.enabled ? "on" : ""}" data-acc-act="toggle" data-id="${aid}" data-enabled="${a.enabled ? "1" : "0"}" title="${a.enabled ? "点击停用" : "点击启用"}" aria-label="启用开关"></button>
    </header>
    <div class="badges">${badges}</div>
    <div class="pools">
      ${renderPool("Vibe 月度池", a.vibe_budget, "vibe")}
      ${renderPool("API 月度池", a.api_budget, "")}
    </div>
    <footer class="acc-foot">
      <div class="acc-stats">
        <span>请求 <b>${fmtNum(a.request_count)}</b></span>
        <span>错误 <b class="${a.error_count ? "e" : ""}">${fmtNum(a.error_count)}</b></span>
        <span title="额度更新时间">${ic("clock", "sm")} ${relTime(a.last_budget_at || a.updated_at)}</span>
      </div>
      <div class="acc-actions">
        ${a.cooldown_remaining_s > 0 ? `<button class="btn sm ghost" data-acc-act="clear_cd" data-id="${aid}">${ic("snow", "sm")}清冷却</button>` : ""}
        ${a.budget_guard_tripped ? `<button class="btn sm ghost" data-acc-act="reset_guard" data-id="${aid}">${ic("unlock", "sm")}解除告警</button>` : ""}
        <button class="icon-btn" data-acc-act="refresh" data-id="${aid}" title="仅刷新此凭据额度">${ic("refresh")}</button>
        <button class="icon-btn" data-acc-act="test" data-id="${aid}" title="测试连通">${ic("play")}</button>
        <button class="icon-btn" data-acc-act="edit" data-id="${aid}" title="编辑">${ic("edit")}</button>
        <button class="icon-btn danger" data-acc-act="delete" data-id="${aid}" title="删除">${ic("trash")}</button>
      </div>
    </footer>
  </article>`;
}

function emptyBlock(icon, title, desc, action = "") {
  return `<div class="empty"><div class="em-ic">${ic(icon)}</div><h4>${title}</h4><p>${desc}</p>${action}</div>`;
}

function selectedProxyKeyMasked() {
  const keys = state.proxy_api_keys_masked || [];
  if (!keys.length) return "sk-vibe-••••";
  const idx = Math.min(Math.max(0, selectedKeyIdx), keys.length - 1);
  return keys[idx] || keys[0];
}

async function fetchProxyKey(idx) {
  const res = await api(`/api/proxy-keys/${encodeURIComponent(idx)}/reveal`, { method: "POST", body: "{}" });
  return res.key || "";
}

function buildSnippet(kind, explicitKey = null) {
  const base = location.origin + "/v1";
  const key = explicitKey || revealedKeyValues.get(selectedKeyIdx) || selectedProxyKeyMasked();
  const port = state.port || 8318;
  const sampleModel = (state.models && state.models[0] && state.models[0].id) ? state.models[0].id : "default-model";
  if (kind === "cpa") {
    return `openai-compatibility:\n  - name: "vibe-proxy"\n    base-url: "http://127.0.0.1:${port}/v1"\n    api-key-entries:\n      - api-key: "${key}"`;
  }
  if (kind === "curl") {
    return `curl ${base}/chat/completions \\\n  -H "Authorization: Bearer ${key}" \\\n  -H "Content-Type: application/json" \\\n  -d '{"model":"${sampleModel}","stream":true,"messages":[{"role":"user","content":"Hello"}]}'`;
  }
  return `from openai import OpenAI\n\nclient = OpenAI(base_url="${base}", api_key="${key}")\nresp = client.chat.completions.create(\n    model="${sampleModel}",\n    messages=[{"role": "user", "content": "Hello"}],\n)\nprint(resp.choices[0].message.content)`;
}

/* ---------------- Render: Overview ---------------- */
function renderOverview() {
  const accs = state.accounts || [];
  const logs = state.logs || [];
  let vibeRem = 0, vibeLim = 0, apiRem = 0, apiLim = 0;
  let vibeCur = "", apiCur = "", vibeHas = false, apiHas = false;
  accs.forEach(a => {
    const v = poolCalc(a.vibe_budget), p = poolCalc(a.api_budget);
    if (v) { vibeHas = true; vibeLim += v.limit; vibeRem += v.rem; if (!vibeCur) vibeCur = v.cur; }
    if (p) { apiHas = true; apiLim += p.limit; apiRem += p.rem; if (!apiCur) apiCur = p.cur; }
  });
  vibeCur = vibeCur || "EUR";
  apiCur = apiCur || "EUR";
  const activeCount = accs.filter(a => a.enabled).length;
  const okLogs = logs.filter(isOk);
  const okRate = logs.length ? (okLogs.length / logs.length) * 100 : null;
  const avgLat = okLogs.length ? Math.round(okLogs.reduce((s, l) => s + Number(l.latency_ms || 0), 0) / okLogs.length) : null;

  $("ovUaLine").textContent = `${state.user_agent || ""} · ${state.host}:${state.port} · 面板 ${state.admin_path}`;

  const vibePct = vibeLim > 0 ? (vibeRem / vibeLim) * 100 : 0;
  $("kpiVibeRem").innerHTML = vibeHas ? `${fmtMoney(vibeRem)}<small>${esc(vibeCur)}</small>` : "—";
  $("kpiVibeSub").textContent = vibeHas ? `总额度 ${fmtMoney(vibeLim, 1)} ${vibeCur} · 已用 ${(vibeLim > 0 ? (100 - vibePct) : 0).toFixed(2)}%` : "等待额度刷新";
  $("kpiVibeRing").innerHTML = ring(vibeHas ? vibePct : 0, levelCls(vibePct) || "brand");

  const apiPct = apiLim > 0 ? (apiRem / apiLim) * 100 : 0;
  const tripped = accs.filter(a => a.budget_guard_tripped).length;
  $("kpiApiRem").innerHTML = apiHas ? `${fmtMoney(apiRem)}<small>${esc(apiCur)}</small>` : "—";
  $("kpiApiSub").textContent = apiHas ? `总额度 ${fmtMoney(apiLim, 1)} ${apiCur} · 告警 ${tripped} 个` : "等待额度刷新";
  $("kpiApiRing").innerHTML = ring(apiHas ? apiPct : 0, levelCls(apiPct));

  const gb = $("kpiGuardBadge");
  if (!state.budget_guard_enabled) { gb.className = "pill"; gb.textContent = "Guard 关闭"; }
  else if (state.budget_guard_auto_pause) { gb.className = "pill ok"; gb.textContent = "自动熔断"; }
  else { gb.className = "pill warn"; gb.textContent = "仅告警"; }

  let nElig = 0, nCool = 0, nTrip = 0, nExh = 0, nOff = 0;
  accs.forEach(a => {
    if (!a.enabled) nOff++;
    else if (accEligible(a)) nElig++;
    else if (a.budget_guard_tripped) nTrip++;
    else if (a.cooldown_remaining_s > 0) nCool++;
    else nExh++;
  });
  if ($("kpiRoutePill")) $("kpiRoutePill").textContent = ROUTING_LABELS[state.routing_strategy] || "粘性路由";
  $("kpiAccs").innerHTML = `${activeCount}<small>/ ${accs.length}</small>`;
  const tot = Math.max(accs.length, 1);
  const segs = [[nElig, "var(--ok-dot)", "可调度"], [nCool, "var(--warn-dot)", "冷却"], [nTrip, "var(--err-dot)", "告警"]];
  if (nExh > 0) segs.push([nExh, "var(--brand)", "耗尽"]);
  segs.push([nOff, "var(--border-strong)", "停用"]);
  $("kpiAccBar").innerHTML = accs.length ? segs.filter(s => s[0]).map(s => `<i style="width:${(s[0] / tot) * 100}%;background:${s[1]}" title="${s[2]} ${s[0]}"></i>`).join("") : "";
  $("kpiAccSub").innerHTML = segs.map(s => `<span><i style="background:${s[1]}"></i>${s[2]} ${s[0]}</span>`).join("");

  $("kpiReqs").innerHTML = `${fmtNum(logs.length)}<small>次</small>`;
  $("kpiLat").textContent = avgLat !== null ? `平均成功延迟 ${fmtMs(avgLat)}` : "暂无成功请求";
  const rp = $("kpiRatePill");
  if (okRate === null) { rp.className = "pill"; rp.textContent = "—"; }
  else { rp.className = "pill " + (okRate >= 95 ? "ok" : okRate >= 80 ? "warn" : "err"); rp.textContent = `成功率 ${okRate.toFixed(1)}%`; }
  $("kpiSpark").innerHTML = sparkline(logs.slice(0, 30).reverse().map(l => Number(l.latency_ms || 0)));

  renderActivity(logs);
  renderDist(logs);

  $("ovBaseUrl").textContent = location.origin + "/v1";
  const keys = state.proxy_api_keys_masked || [];
  const keySel = $("ovKeySelect");
  if (keys.length > 1) {
    selectedKeyIdx = Math.min(Math.max(0, selectedKeyIdx), keys.length - 1);
    syncSelectOptions(keySel, keys.map((m, i) => [String(i), `#${i + 1} · ${m}`]), String(selectedKeyIdx));
    keySel.classList.remove("hidden");
    $("ovKeyMasked").classList.add("hidden");
  } else {
    selectedKeyIdx = 0;
    keySel.classList.add("hidden");
    $("ovKeyMasked").classList.remove("hidden");
    $("ovKeyMasked").textContent = selectedProxyKeyMasked();
  }
  $("snippetPre").innerHTML = hl(buildSnippet(activeSnip));

  $("ovAccList").innerHTML = accs.length
    ? accs.slice(0, 6).map(a => {
        const v = poolCalc(a.vibe_budget);
        const dotCls = !a.enabled ? "muted" : (a.budget_guard_tripped || accExhaustedBlocked(a)) ? "s-err" : !accEligible(a) ? "s-warn" : "s-ok";
        return `<div class="mini-acc" data-goto-acc="1">
          <div class="avatar sm" style="--h:${hueOf(a.label || a.id)}">${initialOf(a.label)}</div>
          <div style="min-width:0">
            <div class="nm"><span class="dot ${dotCls}" style="width:7px;height:7px"></span><span>${esc(a.label)}</span></div>
            <div class="sb">${esc(a.masked)} · P${a.priority} · ${fmtNum(a.request_count)} req</div>
          </div>
          <div class="rt">${v ? `<b>${fmtMoney(v.rem)}</b> / ${fmtMoney(v.limit, 0)} ${esc(v.cur)}<div class="meter"><i class="${levelCls(v.remPct) || "brand"}" style="width:${v.remPct}%"></i></div>` : "暂无额度"}</div>
        </div>`;
      }).join("")
    : emptyBlock("users", "还没有凭据", "添加第一个上游账号开始代理请求", `<button class="btn brand sm" data-open-oauth="vibe">${ic("plus", "sm")}Vibe OAuth 登录</button>`);
}

function renderActivity(logs) {
  const recent = logs.slice(0, 60).reverse();
  const ok = logs.filter(isOk);
  const lats = ok.map(l => Number(l.latency_ms || 0)).sort((a, b) => a - b);
  const p95 = lats.length ? lats[Math.min(lats.length - 1, Math.floor(lats.length * 0.95))] : null;
  const toks = logs.reduce((s, l) => s + Number(l.tokens || 0), 0);
  const errs = logs.filter(l => !isOk(l)).length;
  $("actStats").innerHTML = [
    ["成功", fmtNum(ok.length)],
    ["异常", fmtNum(errs)],
    ["P95 延迟", p95 !== null ? fmtMs(p95) : "—"],
    ["Tokens", fmtNum(toks)]
  ].map(([k, v]) => `<div><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
  if (!recent.length) {
    $("actChart").innerHTML = `<div class="chart-empty">暂无请求记录，接入客户端后这里会显示实时活动</div>`;
    return;
  }
  const max = Math.max(...recent.map(l => Number(l.latency_ms || 0)), 1);
  const bars = recent.map(l => {
    const h = Math.max(4, (Number(l.latency_ms || 0) / max) * 100);
    const c = isOk(l) ? "" : l.status === 499 ? "w" : "e";
    const t = parseLogTime(l.time);
    const tip = `${t ? t.toLocaleTimeString() : l.time} · ${l.model} · ${l.status} · ${fmtMs(l.latency_ms)}${l.tokens ? " · " + l.tokens + " tok" : ""}`;
    return `<i class="${c}" style="height:${h}%" title="${esc(tip)}" data-log-id="${esc(l.id)}"></i>`;
  }).join("");
  const first = parseLogTime(recent[0].time), last = parseLogTime(recent[recent.length - 1].time);
  $("actChart").innerHTML = `<div class="chart">${bars}</div><div class="chart-axis"><span>${first ? first.toLocaleTimeString() : ""}</span><span>峰值 ${fmtMs(max)}</span><span>${last ? last.toLocaleTimeString() : ""}</span></div>`;
}

function renderDist(logs) {
  if (!logs.length) {
    $("ovDist").innerHTML = `<div class="chart-empty" style="height:auto;padding:40px 10px">暂无数据</div>`;
    return;
  }
  const n = logs.length;
  const groups = [
    ["2xx 成功", logs.filter(isOk).length, "", "s-ok"],
    ["499 断开", logs.filter(l => l.status === 499).length, "warn", "s-warn"],
    ["4xx 客户端", logs.filter(l => l.status >= 400 && l.status < 500 && l.status !== 499).length, "low", "s-err"],
    ["5xx 上游", logs.filter(l => l.status >= 500).length, "low", "s-err"]
  ];
  const models = {};
  logs.forEach(l => { models[l.model || "—"] = (models[l.model || "—"] || 0) + 1; });
  const top = Object.entries(models).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const topMax = top.length ? top[0][1] : 1;
  $("ovDist").innerHTML =
    `<div class="sub-title">状态码</div>` +
    groups.map(([k, v, c, sc]) => `<div class="dist-row"><span class="lbl2"><span class="dot ${sc}"></span>${k}</span><div class="meter"><i class="${c}" style="width:${(v / n) * 100}%"></i></div><span class="n">${v}</span></div>`).join("") +
    `<div class="sub-title">热门模型</div>` +
    top.map(([k, v]) => `<div class="dist-row"><span class="lbl2 mono" title="${esc(k)}" style="font-size:11.5px">${esc(k)}</span><div class="meter"><i class="brand" style="width:${(v / topMax) * 100}%"></i></div><span class="n">${v}</span></div>`).join("");
}

/* ---------------- Render: Accounts ---------------- */
function renderAccounts() {
  const all = state.accounts || [];
  const q = ($("accSearch").value || "").trim().toLowerCase();
  $("afAll").textContent = all.length;
  $("afOn").textContent = all.filter(a => a.enabled).length;
  $("afOff").textContent = all.filter(a => !a.enabled).length;
  $("afIssue").textContent = all.filter(accIssue).length;
  const accs = all.filter(a => {
    if (accFilter === "on" && !a.enabled) return false;
    if (accFilter === "off" && a.enabled) return false;
    if (accFilter === "issue" && !accIssue(a)) return false;
    return !q || `${a.label} ${a.masked} ${a.plan_type} ${a.plan_name} ${a.type}`.toLowerCase().includes(q);
  });
  $("accFilterInfo").textContent = `显示 ${accs.length} / ${all.length}`;
  if (!all.length) {
    $("accList").innerHTML = emptyBlock("users", "凭据池为空", "通过 Vibe OAuth 登录或手动导入 API Key 添加账号",
      `<button class="btn brand" data-open-oauth="vibe">${ic("plus")}Vibe OAuth 登录</button>`);
  } else {
    $("accList").innerHTML = accs.length ? accs.map(renderAccountCard).join("") : emptyBlock("search", "没有匹配的凭据", "尝试调整搜索关键字或筛选条件");
  }
}

/* ---------------- Render: Models ---------------- */
function renderModels() {
  const q = ($("modelSearch").value || "").trim().toLowerCase();
  const all = state.models || [];
  const pgModel = $("pgModel");
  const curModel = pgModel.value;
  const filtered = all.filter(m => {
    if (modelSourceFilter === "vibe-catalog" && m.source !== "vibe-catalog") return false;
    if (modelSourceFilter === "other" && m.source === "vibe-catalog") return false;
    if (!q) return true;
    return `${m.id} ${(m.aliases || []).join(" ")} ${m.owned_by || ""}`.toLowerCase().includes(q);
  });

  $("modelList").innerHTML = filtered.length ? filtered.map(m => {
    const ctx = m.max_context_length ? `${Math.round(m.max_context_length / 1024)}K ctx` : "";
    const aliases = (m.aliases || []).slice(0, 4).map(al => `<span class="chip">${esc(al)}</span>`).join("");
    return `<div class="model-item ${m.id === curModel ? "sel" : ""}">
      <div class="model-main">
        <div class="model-id">${esc(m.id)}${m.source === "vibe-catalog" ? `<span class="pill brand" style="height:19px">Vibe</span>` : `<span class="pill" style="height:19px">${esc(m.owned_by || "upstream")}</span>`}</div>
        ${(ctx || aliases) ? `<div class="model-meta">${ctx ? `<span class="chip" style="color:var(--ink-2)">${ctx}</span>` : ""}${aliases}</div>` : ""}
      </div>
      <div class="acts">
        <button class="icon-btn" data-model-act="copy" data-id="${esc(m.id)}" title="复制 ID">${ic("copy")}</button>
        <button class="btn sm" data-model-act="test" data-id="${esc(m.id)}">${ic("play", "sm")}测试</button>
      </div>
    </div>`;
  }).join("") : emptyBlock("layers", all.length ? "没有匹配的模型" : "模型目录为空", all.length ? "尝试其他关键字" : "添加凭据后点击「刷新模型目录」");

  syncSelectOptions(
    pgModel,
    all.map(m => [m.id, `${m.id}${m.source === "vibe-catalog" ? " · Vibe" : ""}`]),
    curModel
  );

  const pgAcc = $("pgAccount");
  syncSelectOptions(
    pgAcc,
    [["", "自动调度（粘性路由）"], ...(state.accounts || []).map(a => [a.id, `${a.label} (${a.masked})`])],
    pgAcc.value
  );
}

/* ---------------- Render: Logs ---------------- */
function getFilteredLogs() {
  const q = ($("logSearch").value || "").trim().toLowerCase();
  const accSel = $("logAccFilter") ? $("logAccFilter").value : "";
  const all = state.logs || [];
  return all.filter(l => {
    if (logStatusFilter === "ok" && !isOk(l)) return false;
    if (logStatusFilter === "err" && isOk(l)) return false;
    if (accSel && l.account !== accSel) return false;
    if (!q) return true;
    return `${l.model} ${l.account} ${l.status} ${l.session_id || ""} ${l.error || ""}`.toLowerCase().includes(q);
  });
}

function renderLogs() {
  const all = state.logs || [];
  const accEl = $("logAccFilter");
  if (accEl) {
    const names = Array.from(new Set([
      ...(state.accounts || []).map(a => a.label).filter(Boolean),
      ...all.map(l => l.account).filter(Boolean)
    ]));
    syncSelectOptions(accEl, [["", "全部凭据"], ...names.map(n => [n, n])], accEl.value);
  }
  const logs = getFilteredLogs();
  $("logCountInfo").textContent = `${logs.length} / ${all.length} 条`;
  const maxLat = Math.max(...logs.map(l => Number(l.latency_ms || 0)), 1);
  $("logBody").innerHTML = logs.length ? logs.map(l => {
    const t = parseLogTime(l.time);
    const sc = statusCls(l.status);
    const w = (Number(l.latency_ms || 0) / maxLat) * 100;
    return `<tr data-log-id="${esc(l.id)}">
      <td class="mono t-time" title="${esc(l.time)}">${t ? t.toLocaleTimeString("zh-CN", { hour12: false }) : esc(l.time)}<span>${t ? relTime(t.getTime() / 1000) : ""}</span></td>
      <td><span class="status ${sc}"><span class="dot"></span>${l.status}</span></td>
      <td class="mono">${esc(l.model)}${l.error ? `<span class="err-snip" title="${esc(l.error)}">${esc(l.error)}</span>` : ""}</td>
      <td>${esc(l.account)}</td>
      <td><span class="tag ${l.stream ? "sse" : ""}">${l.stream ? "SSE" : "JSON"}</span></td>
      <td class="mono r">${l.tokens != null ? fmtNum(l.tokens) : "—"}</td>
      <td class="r"><div class="lat"><div class="meter"><i class="${sc === "s-ok" ? "neutral" : sc === "s-warn" ? "warn" : "low"}" style="width:${w}%"></i></div><span class="mono">${fmtMs(l.latency_ms)}</span></div></td>
    </tr>`;
  }).join("") : `<tr class="no-hover"><td colspan="7">${emptyBlock("list", all.length ? "没有匹配的记录" : "暂无请求记录", all.length ? "调整筛选条件后再试" : "通过 /v1/chat/completions 发起请求后会出现在这里")}</td></tr>`;
}

function openLogDetail(id) {
  const log = (state.logs || []).find(l => String(l.id) === String(id));
  if (!log) return;
  const ok = isOk(log);
  const sc = statusCls(log.status);
  const t = parseLogTime(log.time);
  $("logDetailIc").className = "dlg-ic " + (ok ? "" : "danger");
  $("logDetailTitle").innerHTML = `<span class="status ${sc}" style="font-size:15px"><span class="dot"></span>${log.status}</span> <span style="font-weight:600">${esc(log.model)}</span>`;
  $("logDetailSub").textContent = `#${log.id} · ${t ? t.toLocaleString("zh-CN", { hour12: false }) : log.time}`;
  const pt = Number(log.prompt_tokens || 0), ct = Number(log.completion_tokens || 0), rt = Number(log.reasoning_tokens || 0), ch = Number(log.cached_tokens || 0);
  const tt = Math.max(Number(log.tokens || 0), pt + ct, 1);
  const tokBar = (pt || ct) ? `<div class="tok-bar">
      <i style="width:${(Math.max(pt - ch, 0) / tt) * 100}%;background:#8fb8ff" title="prompt (uncached)"></i>
      <i style="width:${(ch / tt) * 100}%;background:#c9a8ff" title="cached"></i>
      <i style="width:${(Math.max(ct - rt, 0) / tt) * 100}%;background:#ff8205" title="completion"></i>
      <i style="width:${(rt / tt) * 100}%;background:#ffd800" title="reasoning"></i>
    </div>
    <div class="legend" style="margin:0 0 18px"><span><i style="background:#8fb8ff"></i>Prompt</span><span><i style="background:#c9a8ff"></i>Cached</span><span><i style="background:#ff8205"></i>Completion</span><span><i style="background:#ffd800"></i>Reasoning</span></div>` : "";
  const cell = (k, v, full) => `<div class="${full ? "full" : ""}"><div class="k">${k}</div><div class="v">${v}</div></div>`;
  $("logDetailBody").innerHTML =
    `<div class="detail-grid">
      ${cell("凭据", esc(log.account))}
      ${cell("模式", log.stream ? "SSE 流式" : "非流式（SSE 聚合）")}
      ${cell("状态码", `<span class="${sc}">${log.status}</span>`)}
      ${cell("总延迟", fmtMs(log.latency_ms))}
      ${cell("首字延迟 (TTFT)", log.ttft_ms != null ? fmtMs(log.ttft_ms) : "—")}
      ${cell("会话 ID", log.session_id ? esc(log.session_id) : "—")}
      ${cell("模型", esc(log.model), true)}
    </div>
    <div class="sub-title">Token 用量</div>
    <div class="detail-grid">
      ${cell("Total", fmtNum(log.tokens))}
      ${cell("Prompt", fmtNum(log.prompt_tokens))}
      ${cell("Completion", fmtNum(log.completion_tokens))}
      ${cell("Reasoning", fmtNum(log.reasoning_tokens))}
      ${cell("Cached", fmtNum(log.cached_tokens), true)}
    </div>
    ${tokBar}
    ${log.error ? `<div class="sub-title">错误信息</div><pre class="err-pre">${esc(log.error)}</pre>` : ""}`;
  $("logDetailDialog").showModal();
}

/* ---------------- Render: Settings ---------------- */
function renderSettings(syncForm = true) {
  if (syncForm) {
    $("setGuardEn").checked = !!state.budget_guard_enabled;
    $("setGuardPause").checked = !!state.budget_guard_auto_pause;
    if ($("setAllowPayg")) $("setAllowPayg").checked = !!state.allow_payg_overage;
    if ($("setRoutingStrategy")) $("setRoutingStrategy").value = state.routing_strategy || "sticky_priority";
    $("setPollInt").value = state.budget_poll_interval_s || 180;
    $("setModelTtl").value = state.model_catalog_ttl_s || 600;
  }
  $("pwdUserHint").value = state.admin_username || "admin";
  const keys = state.proxy_api_keys_masked || [];
  for (const idx of Array.from(revealedKeyValues.keys())) {
    if (idx >= keys.length) revealedKeyValues.delete(idx);
  }
  $("proxyKeyList").innerHTML = keys.length ? keys.map((masked, i) => {
    const shown = revealedKeyValues.has(i);
    const displayVal = shown ? revealedKeyValues.get(i) : masked;
    return `<div class="key-row">
      <div class="ki">${ic("key")}</div>
      <div class="kv">${esc(displayVal)}<small>${i === 0 ? "主密钥 · 用于接入示例" : "附加密钥 #" + (i + 1)}</small></div>
      <button class="icon-btn" data-key-act="reveal" data-idx="${i}" title="${shown ? "隐藏" : "按需显示"}">${ic(shown ? "eye-off" : "eye")}</button>
      <button class="icon-btn" data-key-act="copy" data-idx="${i}" title="复制">${ic("copy")}</button>
      <button class="icon-btn danger" data-key-act="del" data-idx="${i}" title="${keys.length <= 1 ? "至少保留一个 Key" : "撤销"}" ${keys.length <= 1 ? "disabled" : ""}>${ic("trash")}</button>
    </div>`;
  }).join("") : `<div class="muted">暂无 Key</div>`;

  const env = [
    ["面板路径", state.admin_path],
    ["监听地址", `${state.host}:${state.port}`],
    ["Vibe CLI", state.vibe_version],
    ["User-Agent", state.user_agent],
    ["会话策略", `v${state.session_epoch || 1} · 保持登录 ${state.remember_ttl_days || 30} 天`],
    ["启动时间", state.started_at ? new Date(state.started_at * 1000).toLocaleString("zh-CN", { hour12: false }) : "—"],
    ["运行时长", fmtUptime(state.uptime_s)]
  ];
  $("envInfoBox").innerHTML = env.map(([k, v]) => `<div class="k">${k}</div><div class="v">${esc(v ?? "—")}</div>`).join("");
}

function renderGlobalAlert() {
  const el = $("globalAlertBanner");
  if (!el) return;
  const accs = state.accounts || [];
  const elig = accs.filter(accEligible).length;
  const tripped = accs.filter(a => a.budget_guard_tripped);
  if (tripped.length) {
    const names = tripped.map(a => a.label).slice(0, 3).join("、") + (tripped.length > 3 ? ` 等 ${tripped.length} 个` : "");
    el.className = "alert-banner err";
    el.innerHTML = `<div class="ab-ic">${ic("shield")}</div>
      <div class="ab-txt"><strong>Budget Guard 熔断告警</strong>凭据「${esc(names)}」检测到 API 额度池异常扣费，请及时核查并解除或停用。</div>
      <div class="ab-acts"><button type="button" class="btn sm" data-goto="accounts">前往凭据池</button><button type="button" class="btn sm" data-alert-refresh="1">${ic("refresh", "sm")}刷新额度</button></div>`;
    return;
  }
  if (accs.length > 0 && elig === 0) {
    el.className = "alert-banner";
    el.innerHTML = `<div class="ab-ic">${ic("alert")}</div>
      <div class="ab-txt"><strong>当前无可用凭据可调度</strong>所有 ${accs.length} 个凭据均不可调度（停用、冷却、Vibe 额度已尽或上游未放行），/v1/chat/completions 将返回 503。</div>
      <div class="ab-acts"><button type="button" class="btn sm" data-goto="accounts">前往凭据池</button><button type="button" class="btn sm" data-alert-refresh="1">${ic("refresh", "sm")}刷新状态</button></div>`;
    return;
  }
  if (accs.length === 0) {
    el.className = "alert-banner";
    el.innerHTML = `<div class="ab-ic">${ic("alert")}</div>
      <div class="ab-txt"><strong>尚未配置任何 Vibe 凭据</strong>通过 Vibe OAuth 登录或手动导入上游 API Key 后即可开始代理请求。</div>
      <div class="ab-acts"><button type="button" class="btn sm brand" data-open-oauth="vibe">${ic("plus", "sm")}Vibe OAuth 登录</button></div>`;
    return;
  }
  el.className = "alert-banner hidden";
  el.innerHTML = "";
}

/* ---------------- Render: All ---------------- */
function renderChrome() {
  const accs = state.accounts || [];
  const logs = state.logs || [];
  $("sideVer").textContent = "vibe " + (state.vibe_version || "—");
  $("sideUptime").textContent = fmtUptime(state.uptime_s);
  const elig = accs.filter(accEligible).length;
  $("sideEligible").textContent = `${elig} / ${accs.length}`;
  const h = $("sideHealth");
  if (!accs.length) { h.className = "status-main err"; h.innerHTML = `<span class="dot"></span><span class="t">无可用凭据</span>`; }
  else if (!elig) { h.className = "status-main warn"; h.innerHTML = `<span class="dot live"></span><span class="t">全部凭据不可调度</span>`; }
  else { h.className = "status-main ok"; h.innerHTML = `<span class="dot live"></span><span class="t">运行中</span>`; }

  $("navAccCount").textContent = accs.length;
  const issues = accs.filter(a => a.enabled && a.budget_guard_tripped).length;
  $("navAccCount").classList.toggle("alert", issues > 0);
  $("navModelCount").textContent = (state.models || []).length;
  $("navLogCount").textContent = logs.length;
  const recentErr = logs.slice(0, 20).some(l => !isOk(l) && l.status !== 499);
  $("navLogCount").classList.toggle("alert", recentErr);
  $("syncTime").textContent = new Date().toLocaleTimeString("zh-CN", { hour12: false });
  renderGlobalAlert();
}

function renderAll(syncForm = true) {
  if (!loggedIn) {
    loggedIn = true;
    syncForm = true;
    $("loginGate").classList.add("hidden");
    $("app").classList.remove("hidden");
    switchView(VIEWS.includes(location.hash.slice(1)) ? location.hash.slice(1) : activeView, false);
    applyAutoRefresh();
  }
  renderChrome();
  renderOverview();
  renderAccounts();
  renderModels();
  renderLogs();
  renderSettings(syncForm);
}

async function loadAll(silent = false) {
  if (loadAllInFlight) return loadAllInFlight;
  loadAllInFlight = (async () => {
    try {
      state = await api("/api/status");
      renderAll(!silent);
      return true;
    } catch (e) {
      if (e.message === "unauthorized") return false;
      if (!silent || !loggedIn) toast("加载失败: " + e.message, "err");
      return false;
    } finally {
      loadAllInFlight = null;
    }
  })();
  return loadAllInFlight;
}

async function refreshAllAccounts(ev) {
  const btn = ev && ev.currentTarget;
  setBusy(btn, true);
  try {
    toast("正在刷新全部凭据额度与模型目录…", "info");
    await api("/api/accounts/refresh", { method: "POST", body: "{}" });
    await loadAll();
    toast("刷新完成", "ok");
  } catch (e) {
    if (e.message !== "unauthorized") toast("刷新失败: " + e.message, "err");
  } finally {
    setBusy(btn, false);
  }
}

/* ---------------- OAuth ---------------- */
function setOAuthBadge(cls, text, live) {
  const b = $("oauthPollBadge");
  b.className = "pill " + cls;
  b.innerHTML = `<span class="dot ${live ? "live" : ""}"></span>${esc(text)}`;
}

function openOAuthDialog(mode) {
  oauthMode = mode;
  stopOAuthPoll();
  $("oauthDlgTitle").textContent = mode === "oidc" ? "OIDC Device 登录（实验）" : "Vibe OAuth 登录";
  $("oauthDlgSub").textContent = mode === "oidc"
    ? "通过 OIDC RFC 8628 设备流获取 refresh_token（上游生产网关暂未放行 OIDC，仅作实验预留）。"
    : "通过浏览器 PKCE 流程免回调端口授权，自动获取 Workspace 凭据。";
  $("oauthLabel").value = "";
  $("oauthStartForm").classList.remove("hidden");
  $("oauthActiveBox").classList.add("hidden");
  $("oauthDlgErr").textContent = "";
  $("oauthDialog").showModal();
  setTimeout(() => $("oauthLabel").focus(), 30);
}

async function startOAuthSubmit(e) {
  e.preventDefault();
  const btn = $("btnGenOAuthLink");
  setBusy(btn, true);
  try {
    const label = $("oauthLabel").value.trim();
    const sess = await api(oauthMode === "oidc" ? "/api/oauth/oidc/start" : "/api/oauth/vibe/start", {
      method: "POST", body: JSON.stringify({ label })
    });
    if (!sess.login_url || !sess.login_url.startsWith("https://")) {
      toast("上游返回了非法的授权链接", "err");
      return;
    }
    currentOAuthUrl = sess.login_url;
    currentOAuthCode = sess.user_code || "";
    $("oauthStartForm").classList.add("hidden");
    $("oauthActiveBox").classList.remove("hidden");
    setOAuthBadge("warn", "等待浏览器确认…", true);
    const a = $("oauthUrlA");
    a.href = currentOAuthUrl;
    a.textContent = currentOAuthUrl;
    if (currentOAuthCode) {
      $("oauthCodeWrap").classList.remove("hidden");
      $("oauthCodeText").textContent = currentOAuthCode;
    } else {
      $("oauthCodeWrap").classList.add("hidden");
    }
    $("oauthDlgErr").textContent = "";
    window.open(currentOAuthUrl, "_blank", "noopener,noreferrer");

    stopOAuthPoll();
    const sid = sess.session_id;
    activeOAuthSessionId = sid;
    let errs = 0;
    const pollOnce = async () => {
      if (activeOAuthSessionId !== sid) return;
      try {
        const cur = await api(`/api/oauth/sessions/${encodeURIComponent(sid)}`);
        if (activeOAuthSessionId !== sid) return;
        errs = 0;
        if (cur.status === "completed") {
          stopOAuthPoll();
          setOAuthBadge("ok", "授权成功，凭据已入库", false);
          toast("OAuth 登录成功，凭据已入库！", "ok");
          await loadAll();
          return;
        }
        if (cur.status === "failed" || cur.status === "expired") {
          stopOAuthPoll();
          setOAuthBadge("err", cur.status === "expired" ? "授权已过期" : "授权失败", false);
          $("oauthDlgErr").textContent = cur.error || cur.status;
          return;
        }
      } catch (ex) {
        if (activeOAuthSessionId !== sid) return;
        errs += 1;
        if (ex.message === "unauthorized" || errs >= 3) {
          stopOAuthPoll();
          return;
        }
      }
      if (activeOAuthSessionId === sid) {
        oauthTimer = setTimeout(pollOnce, 2500);
      }
    };
    oauthTimer = setTimeout(pollOnce, 2500);
  } catch (ex) {
    if (ex.message !== "unauthorized") toast("发起授权失败: " + ex.message, "err");
  } finally {
    setBusy(btn, false);
  }
}

/* ---------------- Playground ---------------- */
function setPgPill(cls, text) {
  const p = $("pgStatusPill");
  p.className = "pill " + cls;
  p.innerHTML = `<span class="dot ${cls === "warn" ? "live" : ""}"></span>${esc(text)}`;
}

function renderPgMeta(info) {
  const u = info.usage || {};
  const pills = [];
  if (info.ttft_ms != null) pills.push(`<span class="pill brand">${ic("zap")}TTFT ${fmtMs(info.ttft_ms)}</span>`);
  if (info.latency_ms != null) pills.push(`<span class="pill">${ic("clock")}${fmtMs(info.latency_ms)}</span>`);
  if (info.account) pills.push(`<span class="pill">${ic("users")}${esc(info.account)}</span>`);
  if (info.model) pills.push(`<span class="pill mono">${esc(info.model)}</span>`);
  if (u.prompt_tokens != null || u.completion_tokens != null) {
    pills.push(`<span class="pill mono">${esc(fmtNum(u.prompt_tokens))} → ${esc(fmtNum(u.completion_tokens))} tok</span>`);
  }
  $("pgMeta").innerHTML = pills.join("");
}

async function runPlaygroundTest(e) {
  if (e) e.preventDefault();
  const btn = $("pgRunBtn"), out = $("pgOutput"), tw = $("pgThinkWrap"), tt = $("pgThinkText");
  if (pgAbortCtrl) {
    pgAbortCtrl.abort();
    return;
  }
  if (!$("pgModel").value) { toast("请先选择模型", "err"); return; }
  const useStream = $("pgStream") ? $("pgStream").checked : false;
  const payload = {
    model: $("pgModel").value,
    account_id: $("pgAccount").value,
    reasoning_effort: $("pgEffort").value,
    prompt: $("pgPrompt").value,
    max_tokens: Math.min(1024, Math.max(16, Number($("pgMaxTok").value) || 180)),
    stream: useStream
  };

  setPgPill("warn", useStream ? "流式连接中" : "请求中");
  out.className = "pg-out busy";
  out.innerHTML = `<span class="typing"><i></i><i></i><i></i></span>正在通过完整 Vibe ${esc(state.vibe_version || "")} 协议发送测试请求…`;
  $("pgMeta").innerHTML = "";
  tw.classList.add("hidden");
  tw.open = false;
  tt.textContent = "";

  if (!useStream) {
    setBusy(btn, true);
    try {
      const res = await api("/api/test-chat", { method: "POST", body: JSON.stringify(payload) });
      if (res.ok) {
        setPgPill("ok", "200 OK");
        renderPgMeta(res);
        if (res.reasoning_content) {
          tw.classList.remove("hidden");
          tt.textContent = res.reasoning_content;
        }
        out.className = "pg-out";
        out.textContent = res.content || "（空正文，见上方思考过程）";
        await loadAll(true);
      } else {
        setPgPill("err", `HTTP ${res.status}`);
        renderPgMeta(res);
        out.className = "pg-out err";
        out.textContent = res.error || "请求失败";
      }
    } catch (ex) {
      setPgPill("err", "异常");
      out.className = "pg-out err";
      out.textContent = ex.message;
    } finally {
      setBusy(btn, false);
    }
    return;
  }

  // Streaming SSE path with real-time reasoning + content + TTFT + abort support
  pgAbortCtrl = new AbortController();
  btn.innerHTML = `${ic("x")}停止`;
  btn.classList.remove("primary");
  btn.classList.add("danger");

  let accText = "", accThink = "", metaInfo = { model: payload.model }, finished = false;
  try {
    const resp = await fetch(ADMIN_BASE + "/api/test-chat", {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: pgAbortCtrl.signal
    });
    if (resp.status === 401) { showLogin(); return; }
    const ct = (resp.headers.get("content-type") || "").toLowerCase();
    if (!resp.ok || !ct.includes("text/event-stream")) {
      const d = await resp.json().catch(() => ({}));
      throw new Error(d.error || ("HTTP " + resp.status));
    }

    const reader = resp.body.getReader();
    const dec = new TextDecoder();
    let buf = "";

    const handleFrame = (rawFrame) => {
      let ev = "message", dataLines = [];
      for (const ln of rawFrame.split(/\r?\n/)) {
        if (ln.startsWith("event:")) ev = ln.slice(6).trim();
        else if (ln.startsWith("data:")) dataLines.push(ln.slice(5).trim());
      }
      if (!dataLines.length) return;
      let d;
      try { d = JSON.parse(dataLines.join("\n")); } catch { return; }

      if (ev === "meta") {
        metaInfo = { ...metaInfo, ...d };
        renderPgMeta(metaInfo);
      } else if (ev === "delta") {
        if (d.ttft_ms != null && metaInfo.ttft_ms == null) {
          metaInfo.ttft_ms = d.ttft_ms;
          setPgPill("warn", "生成中");
          renderPgMeta(metaInfo);
        }
        if (d.reasoning_content) {
          if (!accThink) { tw.classList.remove("hidden"); tw.open = true; }
          accThink += d.reasoning_content;
          tt.textContent = accThink;
        }
        if (d.content) {
          if (!accText) out.className = "pg-out";
          accText += d.content;
          out.textContent = accText;
        }
      } else if (ev === "done") {
        finished = true;
        metaInfo = { ...metaInfo, ...d };
        setPgPill("ok", "200 OK");
        renderPgMeta(metaInfo);
        out.className = "pg-out";
        out.textContent = accText || "（空正文，见上方思考过程）";
      } else if (ev === "error") {
        finished = true;
        metaInfo = { ...metaInfo, ...d };
        setPgPill("err", `HTTP ${d.status || 502}`);
        renderPgMeta(metaInfo);
        out.className = "pg-out err";
        out.textContent = d.error || "请求失败";
      }
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      const parts = buf.split(/\r?\n\r?\n/);
      buf = parts.pop() || "";
      for (const p of parts) if (p.trim()) handleFrame(p);
    }
    buf += dec.decode();
    for (const p of buf.split(/\r?\n\r?\n/)) if (p.trim()) handleFrame(p);
    if (!finished) {
      setPgPill("warn", "连接中断");
      out.className = "pg-out";
      if (!accText && !accThink) out.textContent = "（上游连接提前中断，未收到完整响应）";
    }
    await loadAll(true);
  } catch (ex) {
    if (ex.name === "AbortError") {
      setPgPill("warn", "已停止");
      out.className = "pg-out";
      if (!accText) out.textContent = accThink ? "（已手动中止，见上方思考过程）" : "已手动停止测试";
    } else {
      setPgPill("err", "异常");
      out.className = "pg-out err";
      out.textContent = ex.message;
    }
  } finally {
    pgAbortCtrl = null;
    btn.classList.remove("danger");
    btn.classList.add("primary");
    btn.innerHTML = `${ic("send")}发送测试`;
  }
}

/* ---------------- Event Wiring ---------------- */
$("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = $("loginBtn"), err = $("loginErr");
  err.textContent = ""; setBusy(btn, true);
  try {
    const r = await fetch(ADMIN_BASE + "/api/login", {
      method: "POST", credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password: $("loginPass").value, remember: $("loginRemember").checked })
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { err.textContent = d.error || ("登录失败 (" + r.status + ")"); return; }
    $("loginPass").value = "";
    await loadAll();
    toast("登录成功，欢迎回来", "ok");
  } catch (ex) {
    err.textContent = "网络错误: " + ex.message;
  } finally {
    setBusy(btn, false);
  }
});

$("sideNav").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-view]");
  if (b) switchView(b.dataset.view);
});
window.addEventListener("hashchange", () => {
  const v = location.hash.slice(1);
  if (loggedIn && VIEWS.includes(v) && v !== activeView) switchView(v, false);
});
$("btnMenu").addEventListener("click", () => $("app").classList.toggle("nav-open"));
$("scrim").addEventListener("click", () => $("app").classList.remove("nav-open"));

document.addEventListener("click", (e) => {
  const pwBtn = e.target.closest("[data-toggle-pw]");
  if (pwBtn) {
    const inp = $(pwBtn.dataset.togglePw);
    if (inp) {
      const show = inp.type === "password";
      inp.type = show ? "text" : "password";
      pwBtn.innerHTML = ic(show ? "eye-off" : "eye");
    }
    return;
  }
  const ar = e.target.closest("[data-alert-refresh]");
  if (ar) { refreshAllAccounts({ currentTarget: ar }); return; }
  const g = e.target.closest("[data-goto]");
  if (g) { switchView(g.dataset.goto); return; }
  const o = e.target.closest("[data-open-oauth]");
  if (o) { openOAuthDialog(o.dataset.openOauth); return; }
  const c = e.target.closest("[data-close-dlg]");
  if (c) {
    if (c.dataset.closeDlg === "oauthDialog") stopOAuthPoll();
    $(c.dataset.closeDlg).close();
    return;
  }
  if (e.target.closest("[data-goto-acc]")) { switchView("accounts"); return; }
  const bar = e.target.closest(".chart i[data-log-id]");
  if (bar) openLogDetail(bar.dataset.logId);
});

// Click on backdrop closes dialogs
document.querySelectorAll("dialog").forEach(d => {
  d.addEventListener("click", (e) => {
    if (e.target !== d) return;
    const r = d.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) {
      if (d.id === "oauthDialog") stopOAuthPoll();
      d.close();
    }
  });
});
$("oauthDialog").addEventListener("close", stopOAuthPoll);

$("themeSeg").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-theme-mode]");
  if (!b) return;
  localStorage.setItem("vp_theme", b.dataset.themeMode);
  applyTheme();
});

$("btnLogout").addEventListener("click", async () => {
  stopOAuthPoll(); stopAutoRefresh();
  try { await fetch(ADMIN_BASE + "/api/logout", { method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json" }, body: "{}" }); } catch {}
  showLogin();
  toast("已退出登录", "info");
});

$("btnSync").addEventListener("click", async (e) => {
  const b = e.currentTarget;
  setBusy(b, true);
  await loadAll();
  setBusy(b, false);
});
$("btnOvRefresh").addEventListener("click", refreshAllAccounts);
$("btnAccRefresh").addEventListener("click", refreshAllAccounts);
$("btnRefreshModels").addEventListener("click", refreshAllAccounts);
$("btnCopyBase").addEventListener("click", () => copyText(location.origin + "/v1"));
$("btnCopyKey").addEventListener("click", async () => {
  try {
    const realKey = revealedKeyValues.get(selectedKeyIdx) || await fetchProxyKey(selectedKeyIdx);
    copyText(realKey);
  } catch (ex) {
    if (ex.message !== "unauthorized") toast("获取密钥失败: " + ex.message, "err");
  }
});
$("btnCopySnip").addEventListener("click", async () => {
  try {
    const realKey = revealedKeyValues.get(selectedKeyIdx) || await fetchProxyKey(selectedKeyIdx);
    copyText(buildSnippet(activeSnip, realKey));
  } catch (ex) {
    if (ex.message !== "unauthorized") toast("获取密钥失败: " + ex.message, "err");
  }
});
$("ovKeySelect").addEventListener("change", (e) => {
  selectedKeyIdx = Number(e.target.value) || 0;
  $("snippetPre").innerHTML = hl(buildSnippet(activeSnip));
});

$("snippetTabs").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-snip]");
  if (!b) return;
  activeSnip = b.dataset.snip;
  document.querySelectorAll("#snippetTabs button").forEach(x => x.classList.toggle("active", x === b));
  $("snippetPre").innerHTML = hl(buildSnippet(activeSnip));
});

$("oauthStartForm").addEventListener("submit", startOAuthSubmit);
$("btnOpenOAuthUrl").addEventListener("click", () => { if (currentOAuthUrl.startsWith("https://")) window.open(currentOAuthUrl, "_blank", "noopener,noreferrer"); });
$("btnCopyOAuthUrl").addEventListener("click", () => copyText(currentOAuthUrl));
$("btnCopyOAuthCode").addEventListener("click", () => copyText(currentOAuthCode));

$("btnOpenManualKey").addEventListener("click", () => {
  $("mkKey").value = ""; $("mkLabel").value = ""; $("mkPrio").value = "10"; $("mkErr").textContent = "";
  $("manualKeyDialog").showModal();
  setTimeout(() => $("mkKey").focus(), 30);
});
$("manualKeyForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = $("mkSubmitBtn"), err = $("mkErr");
  err.textContent = ""; setBusy(btn, true);
  try {
    await api("/api/accounts/key", {
      method: "POST",
      body: JSON.stringify({ api_key: $("mkKey").value.trim(), label: $("mkLabel").value.trim(), priority: Number($("mkPrio").value || 10) })
    });
    $("manualKeyDialog").close();
    await loadAll();
    toast("Key 已导入并同步额度", "ok");
  } catch (ex) {
    err.textContent = ex.message;
  } finally {
    setBusy(btn, false);
  }
});

$("accSearch").addEventListener("input", renderAccounts);
$("accFilterTabs").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-af]");
  if (!b) return;
  accFilter = b.dataset.af;
  document.querySelectorAll("#accFilterTabs button").forEach(x => x.classList.toggle("active", x === b));
  renderAccounts();
});
$("accList").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-acc-act]");
  if (!btn) return;
  const act = btn.dataset.accAct, id = btn.dataset.id;
  const acc = (state.accounts || []).find(x => x.id === id);
  if (!acc) return;
  try {
    if (act === "toggle") {
      btn.disabled = true;
      const en = btn.dataset.enabled !== "1";
      await api(`/api/accounts/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify({ enabled: en }) });
      await loadAll(true);
      toast(en ? `已启用「${acc.label}」` : `已停用「${acc.label}」`, "ok");
    } else if (act === "clear_cd") {
      await api(`/api/accounts/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify({ clear_cooldown: true }) });
      await loadAll(true); toast("冷却已清除", "ok");
    } else if (act === "reset_guard") {
      await api(`/api/accounts/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify({ reset_guard: true }) });
      await loadAll(true); toast("已解除 Budget Guard 告警", "ok");
    } else if (act === "refresh") {
      setBusy(btn, true);
      try {
        await api(`/api/accounts/${encodeURIComponent(id)}/refresh`, { method: "POST", body: "{}" });
        await loadAll(true);
        toast(`已刷新「${acc.label}」额度状态`, "ok");
      } finally {
        setBusy(btn, false);
      }
    } else if (act === "edit") {
      $("editAccId").value = acc.id;
      $("editAccLabel").value = acc.label;
      $("editAccPrio").value = acc.priority;
      $("editAccSub").textContent = acc.masked;
      $("editAccErr").textContent = "";
      $("editAccDialog").showModal();
    } else if (act === "test") {
      switchView("models");
      $("pgAccount").value = acc.id;
      toast(`已选中「${acc.label}」，点击发送测试即可实测`, "info");
    } else if (act === "delete") {
      openConfirm("删除凭据", `确定永久删除「${acc.label} (${acc.masked})」及其 auths 文件？此操作不可撤销。`, async () => {
        await api(`/api/accounts/${encodeURIComponent(id)}`, { method: "DELETE", body: "{}" });
        await loadAll(true); toast("凭据已删除", "ok");
      }, "删除");
    }
  } catch (ex) {
    btn.disabled = false;
    if (ex.message !== "unauthorized") toast("操作失败: " + ex.message, "err");
  }
});

$("btnResetAccStats").addEventListener("click", () => {
  const id = $("editAccId").value;
  const label = $("editAccLabel").value.trim() || id;
  if (!id) return;
  openConfirm("重置统计计数", `将凭据「${label}」的请求次数和错误次数清零？不影响实际额度池与路由配置。`, async () => {
    await api(`/api/accounts/${encodeURIComponent(id)}`, { method: "PATCH", body: JSON.stringify({ reset_stats: true }) });
    $("editAccDialog").close();
    await loadAll(true);
    toast(`已重置「${label}」的统计计数`, "ok");
  }, "重置");
});

$("editAccForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = $("editAccId").value;
  const btn = $("editAccSubmitBtn");
  setBusy(btn, true);
  try {
    await api(`/api/accounts/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify({ label: $("editAccLabel").value.trim(), priority: Number($("editAccPrio").value) })
    });
    $("editAccDialog").close();
    await loadAll(true);
    toast("凭据设置已更新", "ok");
  } catch (ex) {
    $("editAccErr").textContent = ex.message;
  } finally {
    setBusy(btn, false);
  }
});

$("modelSearch").addEventListener("input", renderModels);
$("modelSourceTabs").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-msrc]");
  if (!b) return;
  modelSourceFilter = b.dataset.msrc;
  document.querySelectorAll("#modelSourceTabs button").forEach(x => x.classList.toggle("active", x === b));
  renderModels();
});
$("modelList").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-model-act]");
  if (!b) return;
  if (b.dataset.modelAct === "copy") copyText(b.dataset.id);
  else if (b.dataset.modelAct === "test") {
    $("pgModel").value = b.dataset.id;
    renderModels();
    $("pgPrompt").focus();
    toast(`已填入模型 ${b.dataset.id}`, "info");
  }
});
$("pgModel").addEventListener("change", renderModels);
$("pgForm").addEventListener("submit", runPlaygroundTest);
$("pgPrompt").addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); if (!$("pgRunBtn").disabled && !pgAbortCtrl) runPlaygroundTest(); }
});

$("logSearch").addEventListener("input", renderLogs);
$("logAccFilter").addEventListener("change", renderLogs);
$("btnExportLogs").addEventListener("click", () => {
  const rows = getFilteredLogs();
  if (!rows.length) { toast("当前筛选结果为空", "info"); return; }
  const blob = new Blob([JSON.stringify(rows, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `vibe-proxy-logs-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.json`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
  toast(`已导出 ${rows.length} 条日志`, "ok");
});
$("logFilterTabs").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-lf]");
  if (!b) return;
  logStatusFilter = b.dataset.lf;
  document.querySelectorAll("#logFilterTabs button").forEach(x => x.classList.toggle("active", x === b));
  renderLogs();
});
$("btnLogRefresh").addEventListener("click", async (e) => { const b = e.currentTarget; setBusy(b, true); await loadAll(); setBusy(b, false); });
$("btnClearLogs").addEventListener("click", () => {
  openConfirm("清空请求日志", "仅清空当前内存中的近期请求日志，不影响账号统计。", async () => {
    await api("/api/logs", { method: "DELETE", body: "{}" });
    await loadAll(true); toast("日志已清空", "ok");
  }, "清空");
});
$("selAutoRefresh").addEventListener("change", (e) => {
  localStorage.setItem("vp_auto_refresh", String(Number(e.target.value) || 0));
  applyAutoRefresh();
  const sec = savedAutoRefreshSec();
  toast(sec ? `已开启每 ${sec} 秒自动刷新` : "已关闭自动刷新", "info");
});
document.addEventListener("visibilitychange", () => {
  if (!loggedIn) return;
  if (document.hidden) {
    stopAutoRefresh();
  } else {
    if (savedAutoRefreshSec() > 0) loadAll(true);
    applyAutoRefresh();
  }
});
$("logBody").addEventListener("click", (e) => {
  const tr = e.target.closest("tr[data-log-id]");
  if (tr) openLogDetail(tr.dataset.logId);
});

$("btnSaveSettings").addEventListener("click", async (e) => {
  const b = e.currentTarget;
  setBusy(b, true);
  try {
    await api("/api/settings", {
      method: "PATCH",
      body: JSON.stringify({
        budget_guard_enabled: $("setGuardEn").checked,
        budget_guard_auto_pause: $("setGuardPause").checked,
        allow_payg_overage: $("setAllowPayg") ? $("setAllowPayg").checked : false,
        routing_strategy: $("setRoutingStrategy").value,
        budget_poll_interval_s: Number($("setPollInt").value),
        model_catalog_ttl_s: Number($("setModelTtl").value)
      })
    });
    await loadAll();
    toast("运行配置已保存并即时生效", "ok");
  } catch (ex) {
    if (ex.message !== "unauthorized") toast("保存失败: " + ex.message, "err");
  } finally {
    setBusy(b, false);
  }
});

$("btnGenProxyKey").addEventListener("click", async (e) => {
  const b = e.currentTarget;
  setBusy(b, true);
  try {
    await api("/api/settings", { method: "PATCH", body: JSON.stringify({ generate_proxy_key: true }) });
    await loadAll(true);
    toast("已生成新的 Proxy API Key", "ok");
  } catch (ex) {
    if (ex.message !== "unauthorized") toast("生成失败: " + ex.message, "err");
  } finally {
    setBusy(b, false);
  }
});

$("customKeyForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const inp = $("customProxyKeyInput");
  const btn = $("btnAddCustomKey");
  const val = inp.value.trim();
  if (val.length < 12) { toast("自定义 Key 长度至少为 12 位", "err"); return; }
  setBusy(btn, true);
  try {
    await api("/api/settings", { method: "PATCH", body: JSON.stringify({ add_proxy_key: val }) });
    inp.value = "";
    inp.type = "password";
    const tgl = document.querySelector('[data-toggle-pw="customProxyKeyInput"]');
    if (tgl) tgl.innerHTML = ic("eye");
    await loadAll(true);
    toast("自定义 Proxy API Key 已添加", "ok");
  } catch (ex) {
    if (ex.message !== "unauthorized") toast("添加失败: " + ex.message, "err");
  } finally {
    setBusy(btn, false);
  }
});

$("btnRevokeAllSessions").addEventListener("click", () => {
  openConfirm("注销其他所有设备", "所有其他浏览器中保存的登录 Cookie 将立即失效（当前设备保持登录）。确定继续？", async () => {
    await api("/api/sessions/revoke-all", { method: "POST", body: "{}" });
    await loadAll(true);
    toast("已注销其他所有设备的会话", "ok");
  }, "全部注销");
});

$("proxyKeyList").addEventListener("click", async (e) => {
  const b = e.target.closest("button[data-key-act]");
  if (!b) return;
  const act = b.dataset.keyAct;
  const idx = Number(b.dataset.idx);
  const maskedList = state.proxy_api_keys_masked || [];
  if (!Number.isInteger(idx) || idx < 0 || idx >= maskedList.length) return;
  if (act === "reveal") {
    if (revealedKeyValues.has(idx)) {
      revealedKeyValues.delete(idx);
      renderSettings(false);
      $("snippetPre").innerHTML = hl(buildSnippet(activeSnip));
    } else {
      setBusy(b, true);
      try {
        const realKey = await fetchProxyKey(idx);
        revealedKeyValues.set(idx, realKey);
        renderSettings(false);
        $("snippetPre").innerHTML = hl(buildSnippet(activeSnip));
      } catch (ex) {
        if (ex.message !== "unauthorized") toast("获取密钥失败: " + ex.message, "err");
      } finally {
        setBusy(b, false);
      }
    }
  } else if (act === "copy") {
    try {
      const realKey = revealedKeyValues.get(idx) || await fetchProxyKey(idx);
      copyText(realKey);
    } catch (ex) {
      if (ex.message !== "unauthorized") toast("获取密钥失败: " + ex.message, "err");
    }
  } else if (act === "del") {
    openConfirm("撤销 Proxy API Key", `确定撤销密钥 ${maskedList[idx]}？使用该 Key 的客户端将无法继续调用。`, async () => {
      await api("/api/settings", { method: "PATCH", body: JSON.stringify({ delete_proxy_key_index: idx }) });
      revealedKeyValues.clear();
      await loadAll(true); toast("已删除该 Proxy Key", "ok");
    }, "撤销");
  }
});

$("pwdForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const err = $("pwdErr"); err.textContent = "";
  const old_password = $("oldPwd").value, new_password = $("newPwd").value, new_password2 = $("newPwd2").value;
  if (new_password !== new_password2) { err.textContent = "两次输入的新密码不一致"; return; }
  const btn = $("pwdSubmitBtn");
  setBusy(btn, true);
  try {
    const res = await api("/api/password", { method: "POST", body: JSON.stringify({ old_password, new_password }) });
    ["oldPwd", "newPwd", "newPwd2"].forEach(i => { $(i).value = ""; });
    toast(
      res.admin_token_rotated
        ? "密码已更新，旧会话已作废（注意：X-Admin-Token 也已自动轮换）"
        : "密码已更新，所有旧会话已作废",
      "ok"
    );
  } catch (ex) {
    err.textContent = ex.message;
  } finally {
    setBusy(btn, false);
  }
});

$("confirmOkBtn").addEventListener("click", async () => {
  const fn = confirmCallback;
  confirmCallback = null;
  $("confirmDialog").close();
  if (fn) {
    try { await fn(); } catch (ex) { if (ex.message !== "unauthorized") toast("操作失败: " + ex.message, "err"); }
  }
});

// Keyboard shortcuts: "/" focuses search, 1-5 switch views
document.addEventListener("keydown", (e) => {
  if (!loggedIn || e.ctrlKey || e.metaKey || e.altKey) return;
  const tag = (e.target.tagName || "").toLowerCase();
  if (tag === "input" || tag === "textarea" || tag === "select" || document.querySelector("dialog[open]")) return;
  if (e.key === "/") {
    const map = { accounts: "accSearch", models: "modelSearch", logs: "logSearch" };
    if (map[activeView]) { e.preventDefault(); $(map[activeView]).focus(); }
  } else if (/^[1-5]$/.test(e.key)) {
    switchView(VIEWS[Number(e.key) - 1]);
  }
});

// Keep uptime / relative times fresh
setInterval(() => {
  if (!loggedIn || !state.started_at) return;
  state.uptime_s = Math.floor(Date.now() / 1000 - state.started_at);
  $("sideUptime").textContent = fmtUptime(state.uptime_s);
}, 30000);

loadAll(true);
</script>
</body>
</html>
"""
