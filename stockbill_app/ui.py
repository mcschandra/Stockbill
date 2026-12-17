"""Embedded desktop and mobile web interfaces."""

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#14303A">
<title>StockBill</title>
<link rel="manifest" href="/manifest.json">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<style>
:root{
  --ink:#14303A; --ink-2:#1F4756; --paper:#F1F4F2; --card:#fff; --line:#D7DFDB; --line-2:#E8EEEB;
  --text:#15262D; --muted:#5B707A; --brand:#0F766E; --brand-d:#0B5A54; --gold:#F2A900; --gold-d:#D99500;
  --warn:#B45309; --warn-bg:#FEF3E2; --danger:#B42318; --danger-bg:#FDECEA; --ok:#15803D; --ok-bg:#E6F4EA;
  --font: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", "Helvetica Neue", Arial, sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0}
body{font:15px/1.5 var(--font);color:var(--text);background:var(--paper);-webkit-text-size-adjust:100%;touch-action:manipulation}
h1,h2,h3,h4,p{margin:0}
h1{font-size:26px;letter-spacing:-.02em;line-height:1.15}
h2{font-size:16px;letter-spacing:-.005em}
button,input,select,textarea{font:inherit;color:inherit}
.num,.num *{font-variant-numeric:tabular-nums}
.muted{color:var(--muted)}
.ic{width:20px;height:20px;flex:none}
[hidden]{display:none!important}
:focus-visible{outline:3px solid #7CC4BB;outline-offset:2px}

/* layout */
#app{display:grid;grid-template-columns:232px minmax(0,1fr);min-height:100vh}
#nav{background:var(--ink);color:#D5E3E0;padding:18px 12px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;gap:3px;overflow:auto}
.brand{color:#fff;font-weight:800;font-size:19px;letter-spacing:-.02em;padding:4px 10px 18px;line-height:1.2;overflow-wrap:anywhere}
.brand small{display:block;margin-top:2px;font-weight:500;font-size:12px;letter-spacing:0;color:#8FB0AA}
#nav>button{all:unset;box-sizing:border-box;display:flex;align-items:center;gap:12px;padding:11px 12px;border-radius:9px;cursor:pointer;font-weight:600;position:relative}
#nav>button:hover{background:rgba(255,255,255,.07)}
#nav>button.active{background:var(--gold);color:#2A1E00}
#nav>button:focus-visible{outline:3px solid #7CC4BB}
.dot{font-style:normal;background:var(--gold);color:#2A1E00;border-radius:99px;min-width:20px;padding:0 6px;font-size:12px;font-weight:800;text-align:center;line-height:20px;margin-left:auto}
#nav>button.active .dot{background:var(--ink);color:#fff}
main{padding:28px 32px 48px;max-width:1240px;width:100%}
main.transaction-main{max-width:none;padding:18px 24px 40px}
.page-head{display:flex;align-items:flex-end;justify-content:space-between;gap:12px;margin-bottom:20px;flex-wrap:wrap}
.page-head p{margin-top:4px}

/* buttons + inputs */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;border:1px solid transparent;border-radius:9px;padding:10px 16px;font-weight:700;cursor:pointer;text-decoration:none;background:var(--brand);color:#fff;min-height:42px;white-space:nowrap}
.btn:hover{background:var(--brand-d)}
.btn.gold{background:var(--gold);color:#2A1E00}.btn.gold:hover{background:var(--gold-d)}
.btn.ghost{background:#fff;color:var(--text);border-color:var(--line)}.btn.ghost:hover{background:var(--line-2)}
.btn.danger{background:#fff;color:var(--danger);border-color:#EBC3BF}.btn.danger:hover{background:var(--danger-bg)}
.btn.sm{padding:6px 12px;min-height:34px;font-size:14px}
.btn.lg{min-height:52px;font-size:17px}
.btn.block{width:100%}
.btn[disabled]{opacity:.55;cursor:not-allowed}
.btn[hidden]{display:none}
.link{all:unset;color:var(--brand);font-weight:700;cursor:pointer;text-decoration:underline;text-underline-offset:3px}
.icon-btn{all:unset;box-sizing:border-box;width:34px;height:34px;border-radius:8px;display:inline-grid;place-items:center;cursor:pointer;color:var(--muted);flex:none}
.icon-btn:hover{background:var(--line-2);color:var(--text)}
.icon-btn:focus-visible{outline:3px solid #7CC4BB}
input,select,textarea{width:100%;border:1px solid var(--line);border-radius:9px;padding:10px 12px;background:#fff;min-height:42px;font-size:16px}
input:focus,select:focus,textarea:focus{outline:3px solid #B5DDD7;border-color:var(--brand)}
label.f{display:flex;flex-direction:column;gap:5px;font-size:13.5px;font-weight:600;color:var(--muted)}
label.f input,label.f select,label.f textarea{font-weight:400;color:var(--text)}
label.check{display:flex;align-items:center;gap:10px;font-weight:600}
label.check input{width:20px;height:20px;min-height:0;accent-color:var(--brand)}
.stack{display:flex;flex-direction:column;gap:14px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{all:unset;box-sizing:border-box;cursor:pointer;padding:7px 14px;border-radius:99px;border:1px solid var(--line);background:#fff;font-weight:600;font-size:14px}
.chip:hover{background:var(--line-2)}
.chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.chip:focus-visible{outline:3px solid #7CC4BB}
.search{position:relative;flex:1;min-width:180px}
.search .ic{position:absolute;left:12px;top:11px;color:var(--muted)}
.search input{padding-left:40px}
.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:14px}
.badge{display:inline-block;border-radius:99px;padding:2px 10px;font-size:13px;font-weight:700;background:var(--line-2);color:var(--muted);white-space:nowrap}
.badge.ok{background:var(--ok-bg);color:var(--ok)}.badge.warn{background:var(--warn-bg);color:var(--warn)}.badge.bad{background:var(--danger-bg);color:var(--danger)}

/* cards + lists */
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px}
.card h2{margin-bottom:12px}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px}
.tile{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px;display:flex;flex-direction:column;gap:2px}
.tile b{font-size:24px;letter-spacing:-.02em;line-height:1.2}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.list{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.row{display:grid;align-items:center;gap:6px 14px;padding:12px 16px;border-bottom:1px solid var(--line-2);width:100%;text-align:left;background:none;border-left:0;border-right:0;border-top:0}
.row:last-child{border-bottom:0}
button.row{cursor:pointer}button.row:hover{background:#F7FAF8}
.r-main{display:flex;flex-direction:column;min-width:0}.r-main b{overflow-wrap:anywhere}
.r-main span{font-size:13.5px}
.r-right{text-align:right}
.archived{opacity:.6}
.prod{grid-template-columns:minmax(0,1fr) 150px 130px 150px}
.cust{grid-template-columns:minmax(0,1fr) 150px 160px}
.credit-row{grid-template-columns:minmax(0,1fr) minmax(260px,1fr) auto 90px}
.invr{grid-template-columns:130px minmax(0,1fr) 150px 110px 90px}
.expense-row{grid-template-columns:minmax(0,1fr) 170px 90px 120px auto}
.expense-date{text-align:right}.expense-amount{text-align:right}
.expense-note{grid-column:1/-1;font-size:13.5px}
.upi-qr{display:flex;align-items:center;gap:16px;padding:14px;border:1px solid var(--line);border-radius:12px;background:#fff}
.upi-qr img{width:148px;height:148px;flex:0 0 148px;background:#fff}
.upi-qr img[hidden]{display:none}
.upi-qr-copy{min-width:0}
.upi-qr-copy p{margin-top:4px}
.r-act{display:flex;gap:6px;justify-content:flex-end}
.empty{padding:26px 16px;text-align:center;color:var(--muted)}
.empty .btn{margin-top:12px}
.mini{display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid var(--line-2);align-items:center}
.mini:last-child{border-bottom:0}
.shortcut-hint{margin-left:auto;flex:none;padding:2px 6px;border:1px solid currentColor;border-radius:5px;font:600 10px/1.4 var(--font);letter-spacing:.01em;opacity:.78;white-space:nowrap}
.search>.shortcut-hint{position:absolute;right:10px;top:9px;z-index:1;background:#fff}
.search input{padding-right:46px}
.icon-btn[data-act="close"]{width:auto;display:flex;align-items:center;gap:4px;padding:0 4px}
button.mini{all:unset;box-sizing:border-box;display:flex;justify-content:space-between;gap:10px;padding:9px 0;border-bottom:1px solid var(--line-2);align-items:center;width:100%;cursor:pointer}
.bars{display:flex;align-items:flex-end;gap:10px;height:170px}
.bar{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;gap:4px;font-size:12.5px;color:var(--muted)}
.bar i{display:block;width:100%;background:var(--brand);border-radius:6px 6px 2px 2px;min-height:3px}
.bar.today i{background:var(--gold)}
.bar em{font-style:normal;font-size:12px;color:var(--text);font-weight:600}

/* billing screen */
.pos{display:flex;flex-direction:column;gap:14px;align-items:stretch}
.pos-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin-top:10px}
.pcard{all:unset;box-sizing:border-box;cursor:pointer;background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px;display:flex;flex-direction:column;gap:2px;min-height:76px}
.pcard:hover{border-color:var(--brand)}
.pcard:focus-visible{outline:3px solid #7CC4BB}
.pcard b{font-size:14.5px;line-height:1.3;overflow-wrap:anywhere}
.pcard .pr{font-weight:800;margin-top:auto}
.pcard small{color:var(--muted)}
.pcard.out{opacity:.5}
.pos-bill{width:100%}
.receipt{background:#fff;border-radius:6px 6px 0 0;padding:18px 18px 22px;position:relative;border:1px solid var(--line);border-bottom:0;margin-bottom:12px}
.receipt::after{content:"";position:absolute;left:-1px;right:-1px;bottom:-11px;height:11px;
  background:linear-gradient(135deg,#fff 50%,transparent 50%) 0 0/16px 11px repeat-x,linear-gradient(225deg,#fff 50%,transparent 50%) 0 0/16px 11px repeat-x;
  filter:drop-shadow(0 1px 0 var(--line))}
.rc-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}
.custbar{display:flex;gap:8px;margin-bottom:8px}
.lines{display:flex;flex-direction:column}
.line{padding:12px 0;border-top:1px dashed var(--line);display:flex;flex-direction:column;gap:8px}
.l-top{display:flex;justify-content:space-between;align-items:flex-start;gap:8px}
.l-mid{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.stepper{display:flex;align-items:center;border:1px solid var(--line);border-radius:9px;overflow:hidden}
.stepper button{all:unset;box-sizing:border-box;width:34px;height:38px;text-align:center;cursor:pointer;font-weight:800;font-size:18px;background:var(--line-2)}
.stepper button:hover{background:var(--line)}
.stepper input{border:0;border-radius:0;width:58px;text-align:center;min-height:38px;padding:4px}
.l-mid .price{width:84px}
.l-total{margin-left:auto;font-weight:800}
.l-sub{font-size:13px}
.totals{margin:6px 0 0;padding-top:10px;border-top:1px dashed var(--line);display:flex;flex-direction:column;gap:5px}
.totals div{display:flex;justify-content:space-between}
.totals dt{color:var(--muted)}.totals dd{margin:0}
.totals .grand{font-size:22px;font-weight:800;padding-top:8px;border-top:2px solid var(--ink);margin-top:6px}
.totals .grand dt{color:var(--text)}
.pay{display:flex;flex-direction:column;gap:10px;margin:14px 0}
.settings-layout{display:grid;grid-template-columns:220px minmax(0,1fr);gap:18px;align-items:start}
.settings-menu{display:flex;flex-direction:column;gap:5px;padding:8px;background:#fff;border:1px solid var(--line);border-radius:12px;position:sticky;top:16px}
.settings-menu button{all:unset;box-sizing:border-box;display:flex;align-items:center;gap:10px;min-height:44px;padding:9px 12px;border-radius:8px;cursor:pointer;font-weight:650;color:var(--muted)}
.settings-menu button:hover{background:var(--line-2);color:var(--text)}
.settings-menu button.active{background:var(--ink);color:#fff}
.settings-menu button:focus-visible{outline:3px solid #7CC4BB}
.settings-content{min-width:0}
.settings-content>.settings-pane>.card{max-width:900px}
.settings-pane[hidden]{display:none}
#mobile-access-qr{max-width:100%;border:1px solid var(--line);background:#fff;padding:8px}

/* dialog */
dialog{border:0;border-radius:14px;padding:0;width:min(520px,94vw);max-height:92vh;box-shadow:0 24px 70px rgba(10,30,36,.4);color:var(--text);background:#fff}
dialog.wide{width:min(760px,96vw)}
dialog[open]{display:flex;flex-direction:column}
dialog::backdrop{background:rgba(10,30,36,.55)}
.dlg-head{display:flex;justify-content:space-between;align-items:center;padding:16px 18px 10px;gap:10px}
.dlg-head h2{margin:0;font-size:18px;overflow-wrap:anywhere}
.dlg-body{padding:4px 18px 18px;overflow:auto}
.dlg-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;padding-top:14px;border-top:1px solid var(--line-2)}
.dlg-actions .push{margin-left:auto}

/* invoice */
.inv{font-size:14.5px}
.inv-top{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;padding-bottom:14px;border-bottom:2px solid var(--ink)}
.inv-top h3{font-size:20px;letter-spacing:-.01em}
.inv-top p{color:var(--muted);font-size:13.5px}
.inv-meta{text-align:right}
.inv-meta b{font-size:17px}
.inv-to{padding:12px 0;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
.inv-to p{font-size:13.5px;color:var(--muted)}
.tbl-wrap{overflow-x:auto}
.inv table{width:100%;border-collapse:collapse}
.inv th{font-size:13px;text-align:right;color:var(--muted);font-weight:700;padding:8px 6px;border-bottom:1px solid var(--line)}
.inv td{padding:9px 6px;border-bottom:1px solid var(--line-2);text-align:right;vertical-align:top}
.inv th:first-child,.inv td:first-child{text-align:left}
.inv td small{display:block;color:var(--muted)}
.inv-sum{margin-left:auto;width:min(300px,100%);padding-top:10px}
.inv-sum div{display:flex;justify-content:space-between;padding:3px 0}
.inv-sum .g{font-size:18px;font-weight:800;border-top:2px solid var(--ink);margin-top:6px;padding-top:8px}
.inv-pay{margin-top:12px;font-size:13.5px;color:var(--muted)}
.inv-foot{margin-top:16px;text-align:center;color:var(--muted);font-size:13.5px}
.void-mark{color:var(--danger);font-weight:800;border:2px solid var(--danger);border-radius:6px;padding:0 8px;display:inline-block;margin-top:4px}

.fy-bar{display:flex;align-items:center;justify-content:flex-end;gap:8px;margin-bottom:16px;color:var(--muted);font-weight:700}
.fy-bar select{width:auto;min-width:150px;padding:7px 10px;min-height:38px}
.custbar{align-items:flex-end}
.custbar .f{flex:1}
.keyboard-help{padding:9px 12px;background:var(--card);border:1px solid var(--line);border-radius:9px}
.pay .chip{align-self:flex-start}
.login-screen{position:fixed;inset:0;z-index:200;background:var(--paper);display:grid;place-items:center;padding:20px}
.login-card{width:min(420px,100%);background:var(--card);padding:30px;border:1px solid var(--line);border-radius:16px;box-shadow:0 16px 50px rgba(10,30,36,.14)}
.login-card h1{margin-bottom:8px}
.login-card .btn{width:100%}
.login-error{min-height:1.5em;color:var(--danger);font-weight:600}
#login-screen[hidden],#app[hidden]{display:none}
.toast-host{position:fixed;left:0;right:0;bottom:calc(84px + env(safe-area-inset-bottom));display:flex;flex-direction:column;align-items:center;gap:8px;pointer-events:none;z-index:99}
.toast{background:var(--ink);color:#fff;padding:11px 16px;border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.25);max-width:min(92vw,460px);font-weight:600}
.toast.err{background:var(--danger)}.toast.ok{background:var(--brand-d)}
#print-area{display:none}

@media (max-width:1000px){
  .tiles{grid-template-columns:1fr 1fr}
  .grid2{grid-template-columns:1fr}
}
@media (max-width:860px){
  #app{grid-template-columns:1fr}
  #nav{position:fixed;top:auto;bottom:0;left:0;right:0;height:auto;flex-direction:row;padding:6px 4px calc(6px + env(safe-area-inset-bottom));gap:0;z-index:30;box-shadow:0 -4px 20px rgba(10,30,36,.25);overflow:visible}
  .brand{display:none}
  #nav>button{flex:1;flex-direction:column;gap:2px;padding:6px 2px;font-size:11px;justify-content:center;text-align:center;min-width:0}
  #nav>button span{max-width:100%;overflow:hidden;text-overflow:ellipsis}
  #nav>button .shortcut-hint{padding:0 3px;font-size:9px}
  #nav>button .dot{position:absolute;top:0;right:8px;margin:0;min-width:18px;line-height:18px;font-size:11px}
  main{padding:18px 14px calc(96px + env(safe-area-inset-bottom))}
  h1{font-size:23px}
  .prod{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"m s" "p a"}
  .prod .r-main{grid-area:m}.prod .r-price{grid-area:p}.prod .r-stock{grid-area:s;justify-self:end}.prod .r-act{grid-area:a}
  .cust{grid-template-columns:minmax(0,1fr) auto}
  .cust .r-act{grid-column:1/-1;justify-content:flex-start}
  .credit-row{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"customer total" "detail detail" "actions actions"}
  .credit-row .credit-customer{grid-area:customer}.credit-row .credit-detail{grid-area:detail}
  .credit-row .credit-total{grid-area:total}.credit-row .r-act{grid-area:actions}
  .invr{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"n t" "c s" "d d"}
  .invr .a{grid-area:n}.invr .b{grid-area:c}.invr .c{grid-area:d}.invr .d{grid-area:t;text-align:right}.invr .e{grid-area:s;justify-self:end}
    .expense-row{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"main date" "method amount" "note note" "actions actions"}
    .expense-row .r-main{grid-area:main}.expense-row .expense-date{grid-area:date}.expense-row .expense-method{grid-area:method}.expense-row .expense-amount{grid-area:amount}.expense-row .expense-note{grid-area:note}.expense-row .r-act{grid-area:actions;justify-content:flex-start}
  dialog{margin:auto 0 0;width:100%;max-width:100%;border-radius:16px 16px 0 0;max-height:94vh}
  dialog.wide{width:100%}
  .two{grid-template-columns:1fr 1fr}
  .tile b{font-size:21px}
  main.transaction-main{padding:14px 10px calc(96px + env(safe-area-inset-bottom))}
  .settings-layout{grid-template-columns:1fr;gap:12px}
  .settings-menu{position:static;flex-direction:row;overflow-x:auto;gap:4px;padding:5px;scrollbar-width:thin}
  .settings-menu button{flex:0 0 auto;min-height:40px;padding:8px 11px;white-space:nowrap}
  .settings-content>.settings-pane>.card{max-width:none}
  .pos-grid{grid-template-columns:repeat(auto-fill,minmax(132px,1fr));gap:7px}
  .upi-qr{align-items:flex-start;gap:10px;padding:10px}
  .upi-qr img{width:116px;height:116px;flex-basis:116px}
}
@media (prefers-reduced-motion:no-preference){
  dialog[open]{animation:pop .16s ease-out}
  @keyframes pop{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
}
@media print{
  body{background:#fff}
  #app,.toast-host,dialog{display:none !important}
  #print-area{display:block}
  @page{margin:12mm}
}
</style>
</head>
<body>
<section id="login-screen" class="login-screen" aria-labelledby="login-title">
  <form id="login-form" class="login-card stack">
    <div class="brand" style="color:var(--ink);padding:0">StockBill<small style="color:var(--muted)">Secure shop access</small></div>
    <div><h1 id="login-title">Sign in</h1><p id="login-message" class="muted">Sign in with your account email and password.</p></div>
    <label class="f"><span>Email</span><input id="login-email" type="email" name="email" autocomplete="username" maxlength="254" required></label>
    <label id="login-recovery-wrap" class="f" hidden><span>Recovery key</span><input id="login-recovery-key" name="recovery_key" autocomplete="off" maxlength="32" placeholder="XXXX-XXXX-XXXX-XXXX" disabled></label>
    <label id="login-password-wrap" class="f"><span id="login-password-label">Password</span><input id="login-password" type="password" name="password" autocomplete="current-password" minlength="8" maxlength="256" required></label>
    <label id="login-confirm-wrap" class="f" hidden><span id="login-confirm-label">Confirm password</span><input id="login-confirm-password" type="password" name="confirm_password" autocomplete="new-password" minlength="8" maxlength="256" disabled></label>
    <p id="login-error" class="login-error" role="alert"></p>
    <button id="login-submit" class="btn">Sign in</button>
    <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap">
      <button type="button" id="forgot-toggle" class="link" hidden>Forgot password?</button>
      <button type="button" id="reset-back" class="link" hidden>Back to sign in</button>
    </div>
  </form>
</section>
<div id="app" hidden>
  <nav id="nav" aria-label="Main"></nav>
  <main id="main" tabindex="-1"></main>
</div>
<dialog id="dlg" aria-modal="true"></dialog>
<div id="toasts" class="toast-host" role="status" aria-live="polite"></div>
<div id="print-area"></div>

<script>
(() => {
'use strict';
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const r2 = x => Math.round((x + Number.EPSILON) * 100) / 100;
const num = v => { const n = parseFloat(v); return Number.isFinite(n) ? n : 0; };

const ICONS = {
  home:'<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>',
  bill:'<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
  box:'<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/>',
  users:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><path d="M16 4.5a3.5 3.5 0 010 7M18 14.3c2 .7 3.5 2.6 3.5 5.7"/>',
  list:'<path d="M8 6h13M8 12h13M8 18h13"/><circle cx="3.5" cy="6" r="1"/><circle cx="3.5" cy="12" r="1"/><circle cx="3.5" cy="18" r="1"/>',
  gear:'<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/>',
  plus:'<path d="M12 5v14M5 12h14"/>',
  search:'<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>',
  x:'<path d="M6 6l12 12M18 6L6 18"/>',
  print:'<path d="M6 9V3h12v6M6 18H4v-7h16v7h-2"/><path d="M7 14h10v7H7z"/>'
  ,book:'<path d="M4 5.5A2.5 2.5 0 016.5 3H20v17H6.5A2.5 2.5 0 014 17.5z"/><path d="M4 6h12M8 8v5l2-1 2 1V8M6.5 20A2.5 2.5 0 014 17.5"/>'
};
const ic = n => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[n]}</svg>`;

/* ---------- state ---------- */
const S = {
  settings: {}, info: {}, products: [], customers: [], invoices: [], view: 'dashboard',
  cart: [], cartCustomer: '', pay: {mode: 'full', amount: '', method: 'Cash', notes: ''},
  posQuery: '', q: {products: '', customers: '', invoices: '', expenses: ''}, lowOnly: false, archived: false,
  invStatus: 'all', invCustomer: '', current: null, focusPos: false,
  financialYear: '', financialYears: [], settingsSection: 'shop', activityCategory: 'all'
};
try {
  S.cart = JSON.parse(localStorage.getItem('sb_cart') || '[]');
  S.cart.forEach(line => { delete line.disc; });
} catch (_) { S.cart = []; }
const saveCart = () => { try { localStorage.setItem('sb_cart', JSON.stringify(S.cart)); } catch (_) {} };

/* ---------- formatting ---------- */
const fmtMoney = n => (S.settings.currency || '\u20b9') + Number(n || 0).toLocaleString('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const fmtQty = n => (Math.round(Number(n || 0) * 1000) / 1000).toLocaleString('en-IN', {maximumFractionDigits: 3});
const fmtDate = s => {
  const d = new Date(String(s).replace(' ', 'T'));
  return d.toLocaleDateString('en-IN', {day: '2-digit', month: 'short', year: 'numeric'}) + ', ' +
         d.toLocaleTimeString('en-IN', {hour: '2-digit', minute: '2-digit'});
};
const fmtDay = s => new Date(String(s).replace(' ', 'T')).toLocaleDateString('en-IN', {day: '2-digit', month: 'short'});
const statusBadge = s => ({paid: '<span class="badge ok">Paid</span>', partial: '<span class="badge warn">Part paid</span>',
  unpaid: '<span class="badge bad">Unpaid</span>', void: '<span class="badge">Void</span>'}[s] || '');
const stockBadge = p => {
  const cls = p.stock <= 0 ? 'bad' : (p.stock <= p.low_stock ? 'warn' : 'ok');
  const label = p.stock <= 0 ? 'Out of stock' : `${fmtQty(p.stock)} ${esc(p.unit)}`;
  return `<span class="badge ${cls}">${label}</span>`;
};
const matches = (p, q) => !q || `${p.name} ${p.sku} ${p.category}`.toLowerCase().includes(q.toLowerCase());

/* ---------- api ---------- */
let sessionToken = '', accountConfigured = false, recoveryKeyConfigured = false, resetMode = false, sessionActive = false;
let upiQrUrl = '', upiQrRequest = 0;
let mobileAccessQrUrl = '';
try { localStorage.removeItem('sb_pin'); } catch (_) {}
function setLoginMode(mode, message = '') {
  resetMode = mode === 'reset';
  $('#login-password').value = '';
  $('#login-confirm-password').value = '';
  $('#login-recovery-key').value = '';
  $('#login-error').textContent = message;
  const isCreate = mode === 'create';
  const isReset = mode === 'reset';
  const needsConfirm = isCreate || isReset;
  const canReset = !isReset || recoveryKeyConfigured;
  $('#login-recovery-wrap').hidden = !isReset;
  $('#login-recovery-key').disabled = !isReset || !canReset;
  $('#login-recovery-key').required = isReset && canReset;
  $('#login-password-wrap').hidden = isReset && !canReset;
  $('#login-password').disabled = isReset && !canReset;
  $('#login-password').required = !(isReset && !canReset);
  $('#login-password-label').textContent = isReset ? 'New password' : 'Password';
  $('#login-password').autocomplete = (isCreate || isReset) ? 'new-password' : 'current-password';
  $('#login-confirm-wrap').hidden = !needsConfirm || (isReset && !canReset);
  $('#login-confirm-password').disabled = !needsConfirm || (isReset && !canReset);
  $('#login-confirm-password').required = needsConfirm && canReset;
  $('#login-confirm-label').textContent = isReset ? 'Confirm new password' : 'Confirm password';
  $('#login-submit').hidden = isReset && !canReset;
  $('#login-submit').disabled = isReset && !canReset;
  $('#forgot-toggle').hidden = !accountConfigured || isReset;
  $('#reset-back').hidden = !isReset;
  if (isCreate) {
    $('#login-title').textContent = 'Create your account';
    $('#login-message').textContent = 'Create the email and password you will use to sign in. Passwords need at least 8 characters.';
    $('#login-submit').textContent = 'Create account';
  } else if (isReset) {
    $('#login-title').textContent = 'Reset password';
    $('#login-message').textContent = canReset
      ? 'Enter your account email and one-time recovery key from the computer running StockBill.'
      : 'No recovery key has been generated for this account yet. Sign in with your current password and generate one in Settings > Account & security, or update the local JSON backup while the server is stopped.';
    $('#login-submit').textContent = 'Reset password';
  } else {
    $('#login-title').textContent = 'Sign in';
    $('#login-message').textContent = 'Sign in with your account email and password.';
    $('#login-submit').textContent = 'Sign in';
  }
  (isReset && canReset ? $('#login-recovery-key') : $('#login-email')).focus();
}
function showLogin(hasAccount, message = '', hasRecovery = recoveryKeyConfigured) {
  sessionToken = '';
  sessionActive = false;
  clearUpiQr();
  clearMobileAccessQr();
  accountConfigured = hasAccount;
  recoveryKeyConfigured = !!hasRecovery;
  $('#app').hidden = true;
  $('#login-screen').hidden = false;
  setLoginMode(hasAccount ? 'login' : 'create', message);
}
async function api(path, opts = {}) {
  const headers = {};
  if (opts.body !== undefined) headers['Content-Type'] = 'application/json';
  if (sessionToken) headers['X-Session-Token'] = sessionToken;
  let res;
  try {
    res = await fetch('/api' + path, {method: opts.method || 'GET', headers, body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined});
  } catch (_) { throw new Error("Can't reach the server. Is StockBill still running?"); }
  if (res.status === 401) {
    showLogin(true, 'Your session expired. Sign in again.');
    throw new Error('Your session expired. Sign in again.');
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || 'Something went wrong');
  return data;
}
function reportClientError(message, stack = '') {
  if (!sessionActive) return;
  const headers = {'Content-Type': 'application/json'};
  if (sessionToken) headers['X-Session-Token'] = sessionToken;
  fetch('/api/client-errors', {
    method: 'POST', headers,
    body: JSON.stringify({message: String(message).slice(0, 500), stack: String(stack).slice(0, 1200)})
  }).then(response => {
    if (!response.ok) console.error('Could not save the browser error in the activity log.');
  }).catch(error => console.error('Could not send the browser error to StockBill.', error));
}
window.addEventListener('error', event => {
  reportClientError(event.message || 'Uncaught browser error', event.error && event.error.stack);
});
window.addEventListener('unhandledrejection', event => {
  const reason = event.reason;
  reportClientError(reason && reason.message ? reason.message : String(reason), reason && reason.stack);
});
async function download(path, name) {
  const headers = {}; if (sessionToken) headers['X-Session-Token'] = sessionToken;
  const r = await fetch('/api' + path, {headers});
  if (r.status === 401) {
    showLogin(true, 'Your session expired. Sign in again.');
    throw new Error('Your session expired. Sign in again.');
  }
  if (!r.ok) throw new Error('Download failed');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(await r.blob()); a.download = name;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}
function clearUpiQr() {
  upiQrRequest++;
  if (upiQrUrl) URL.revokeObjectURL(upiQrUrl);
  upiQrUrl = '';
}
function clearMobileAccessQr() {
  if (mobileAccessQrUrl) URL.revokeObjectURL(mobileAccessQrUrl);
  mobileAccessQrUrl = '';
}
async function loadMobileAccessQr() {
  const image = $('#mobile-access-qr'), message = $('#mobile-access-qr-error');
  if (!image || !message) return;
  message.textContent = 'Generating mobile access QR...';
  image.hidden = true;
  try {
    const headers = {};
    if (sessionToken) headers['X-Session-Token'] = sessionToken;
    const response = await fetch('/api/mobile-access-qr', {headers});
    if (response.status === 401) {
      showLogin(true, 'Your session expired. Sign in again.');
      return;
    }
    if (!response.ok) {
      const result = await response.json().catch(() => ({}));
      throw new Error(result.error || 'Could not generate the mobile access QR.');
    }
    const objectUrl = URL.createObjectURL(await response.blob());
    clearMobileAccessQr();
    mobileAccessQrUrl = objectUrl;
    image.src = objectUrl;
    image.hidden = false;
    message.textContent = '';
  } catch (error) {
    message.textContent = `Could not generate the mobile access QR: ${error.message}`;
  }
}
async function refreshUpiQr(amount) {
  const image = $('#upi-qr-image'), message = $('#upi-qr-message');
  const request = ++upiQrRequest;
  if (upiQrUrl) URL.revokeObjectURL(upiQrUrl);
  upiQrUrl = '';
  if (!image || !message) return;
  image.hidden = true;
  image.removeAttribute('src');
  const amountLabel = $('.upi-qr-copy b');
  if (amountLabel) {
    amountLabel.textContent = amount > 0
      ? `Scan to pay ${fmtMoney(amount)}`
      : 'Enter the part-payment amount';
  }
  image.alt = `UPI payment QR for ${fmtMoney(amount)}`;
  if (!S.settings.upi_id) {
    message.textContent = 'Add your UPI ID in Settings to generate a payment QR.';
    return;
  }
  if (!(amount > 0)) {
    message.textContent = 'Enter a part-payment amount to generate its QR.';
    return;
  }
  message.textContent = 'Generating payment QR...';
  try {
    const headers = {};
    if (sessionToken) headers['X-Session-Token'] = sessionToken;
    const response = await fetch(`/api/upi-qr?amount=${encodeURIComponent(amount.toFixed(2))}`, {headers});
    if (response.status === 401) {
      showLogin(true, 'Your session expired. Sign in again.');
      return;
    }
    if (!response.ok) {
      const result = await response.json().catch(() => ({}));
      throw new Error(result.error || 'Could not generate the payment QR.');
    }
    const objectUrl = URL.createObjectURL(await response.blob());
    if (request !== upiQrRequest) {
      URL.revokeObjectURL(objectUrl);
      return;
    }
    upiQrUrl = objectUrl;
    image.src = objectUrl;
    image.hidden = false;
    message.textContent = '';
  } catch (error) {
    if (request !== upiQrRequest) return;
    message.textContent = `Could not generate the payment QR: ${error.message}`;
    reportClientError(error.message, error.stack);
  }
}

/* ---------- ui helpers ---------- */
function toast(msg, kind = '') {
  const t = document.createElement('div'); t.className = 'toast ' + kind; t.textContent = msg;
  const d = $('#dlg'); (d.open ? d : $('#toasts')).append(t);
  if (d.open) { t.style.cssText = 'position:fixed;left:50%;transform:translateX(-50%);bottom:24px;z-index:100'; }
  setTimeout(() => t.remove(), 3400);
}
function openModal(title, body, opts = {}) {
  const d = $('#dlg'); d.dataset.locked = opts.locked ? '1' : ''; d.classList.toggle('wide', !!opts.wide);
  d.innerHTML = `<div class="dlg-head"><h2>${esc(title)}</h2>${opts.locked ? '' : `<button class="icon-btn" data-act="close" aria-label="Close">${ic('x')}</button>`}</div><div class="dlg-body">${body}</div>`;
  if (!d.open) d.showModal();
  return d;
}
const closeModal = () => { const d = $('#dlg'); if (d.open) d.close(); };
$('#dlg').addEventListener('cancel', e => { if ($('#dlg').dataset.locked) e.preventDefault(); });
$('#dlg').addEventListener('click', e => { const d = $('#dlg'); if (e.target === d && !d.dataset.locked) d.close(); });
const field = (label, name, val = '', attrs = '') => `<label class="f"><span>${label}</span><input name="${name}" value="${esc(val)}" ${attrs}></label>`;

/* ---------- event wiring ---------- */
const actions = {}, forms = {}, inputs = {}, changes = {};
const guard = p => Promise.resolve(p).catch(err => toast(err.message || String(err), 'err'));
$('#forgot-toggle').addEventListener('click', () => setLoginMode('reset'));
$('#reset-back').addEventListener('click', () => setLoginMode('login'));
$('#login-form').addEventListener('submit', async e => {
  e.preventDefault();
  const button = $('#login-submit');
  button.disabled = true;
  $('#login-error').textContent = '';
  const email = $('#login-email').value.trim();
  const password = $('#login-password').value;
  const confirmPassword = $('#login-confirm-password').value;
  const recoveryKey = $('#login-recovery-key').value.trim();
  try {
    const endpoint = resetMode ? '/api/reset-password' : '/api/login';
    const payload = resetMode
      ? {email, recovery_key: recoveryKey, new_password: password, confirm_password: confirmPassword}
      : {email, password, ...(accountConfigured ? {} : {confirm_password: confirmPassword})};
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload)
    });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) {
      $('#login-error').textContent = result.error || (resetMode ? 'Could not reset password.' : 'Sign in failed.');
      return;
    }
    const wasReset = resetMode;
    const wasCreate = !accountConfigured;
    sessionToken = result.session_token;
    accountConfigured = true;
    if (result.recovery_key) recoveryKeyConfigured = true;
    resetMode = false;
    sessionActive = true;
    $('#login-screen').hidden = true;
    $('#app').hidden = false;
    await startApp();
    if (result.recovery_key) {
      showRecoveryKeyModal(result.recovery_key, wasReset ? 'reset' : (wasCreate ? 'created' : 'rotated'));
    }
  } catch (err) {
    $('#login-error').textContent = err.message || 'Could not sign in.';
  } finally {
    button.disabled = false;
  }
});
document.addEventListener('click', e => {
  const el = e.target.closest('[data-act]'); if (!el || !actions[el.dataset.act]) return;
  e.preventDefault(); guard(actions[el.dataset.act](el, e));
});
document.addEventListener('submit', e => {
  const f = e.target.closest('form[data-form]'); if (!f) return;
  e.preventDefault();
  if (!forms[f.dataset.form]) return;
  const submitBtn = f.querySelector('button:not([type="button"])');
  if (submitBtn) submitBtn.disabled = true;
  guard(Promise.resolve(forms[f.dataset.form](f)).finally(() => {
    if (submitBtn) submitBtn.disabled = false;
  }));
});
document.addEventListener('input', e => { const k = e.target.dataset && e.target.dataset.in; if (k && inputs[k]) inputs[k](e.target, e); });
document.addEventListener('change', e => { const k = e.target.dataset && e.target.dataset.ch; if (k && changes[k]) changes[k](e.target, e); });
const debounce = (fn, ms = 250) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };

/* ---------- data ---------- */
const refreshProducts = async () => { S.products = await api('/products'); };
const refreshCustomers = async () => { S.customers = await api('/customers'); };
async function loadAll() {
  [S.settings, S.info, S.products, S.customers, S.financialYears] = await Promise.all([
    api('/settings'), api('/info'), api('/products'), api('/customers'), api('/financial-years')
  ]);
  let savedYear = '';
  try { savedYear = localStorage.getItem('sb_financial_year') || ''; } catch (_) {}
  const validYears = S.financialYears.years.map(year => year.start);
  S.financialYear = savedYear === 'all' || validYears.includes(savedYear)
    ? savedYear : S.financialYears.current;
  document.title = S.settings.business_name + ' | StockBill';
  // Keep pending cart prices and stock aligned with the item catalog.
  S.cart = S.cart.filter(l => S.products.some(p => p.id === l.product_id && p.active))
    .map(line => {
      const product = S.products.find(item => item.id === line.product_id);
      return {...line, name: product.name, sku: product.sku, unit: product.unit,
        price: product.price, tax_rate: product.tax_rate, stock: product.stock};
    });
  saveCart();
}

/* ---------- navigation ---------- */
const PAY_METHODS = ['Cash', 'UPI', 'Card', 'Bank', 'Other'];
const VIEWS = {
  dashboard: {label: 'Home', icon: 'home'},
  products: {label: 'Items', icon: 'box'}, customers: {label: 'Customers', icon: 'users'},
  invoices: {label: 'Invoices', icon: 'list'}, accounts: {label: 'Accounts', icon: 'book'}, settings: {label: 'Settings', icon: 'gear'}
};
const NAV_SHORTCUTS = Object.fromEntries(Object.keys(VIEWS).map((id, i) => [id, String(i + 1)]));
const financialYearLabel = start => `FY ${start}-${String(Number(start) + 1).slice(-2)}`;
const financialYearQuery = () => `?financial_year=${encodeURIComponent(S.financialYear || 'all')}`;
function financialYearControl() {
  const years = S.financialYears.years || [];
  return `<div class="fy-bar"><label for="financial-year">Financial year</label><select id="financial-year" data-ch="financial-year">
    <option value="all" ${S.financialYear === 'all' ? 'selected' : ''}>All years</option>
    ${years.map(year => `<option value="${year.start}" ${S.financialYear === year.start ? 'selected' : ''}>${esc(year.label)}</option>`).join('')}
  </select></div>`;
}
changes['financial-year'] = el => {
  S.financialYear = el.value;
  try { localStorage.setItem('sb_financial_year', S.financialYear); } catch (_) {}
  render();
};
const ACTION_SHORTCUTS = {
  'new-bill': {label: 'N', key: 'n', global: true},
  'new-product': {label: 'I', key: 'i', global: true},
  'new-customer': {label: 'C', key: 'c', global: true},
  'new-expense': {label: 'E', key: 'e', global: true},
  logout: {label: 'O', key: 'o', global: true},
  'save-bill': {label: 'F2', key: 'f2', allowTyping: true},
  'clear-cart': {label: 'F3', key: 'f3', allowTyping: true, billing: true},
  'pay-cash': {label: 'F5', key: 'f5', allowTyping: true, billing: true, method: 'Cash'},
  'pay-upi': {label: 'F6', key: 'f6', allowTyping: true, billing: true, method: 'UPI'},
  'pay-credit': {label: 'F7', key: 'f7', allowTyping: true, billing: true, method: 'credit'},
  'save-settings': {label: 'F4', key: 'f4', allowTyping: true},
  'print-inv': {label: 'P', key: 'p', dialog: true},
  'pay-inv': {label: 'R', key: 'r', dialog: true},
  'void-inv': {label: 'V', key: 'v', dialog: true},
  'dl-csv': {label: 'X', key: 'x'},
  'dl-expenses': {label: 'X', key: 'x'},
  'dl-backup': {label: 'B', key: 'b'},
  'toggle-low': {label: 'L', key: 'l'},
  'toggle-archived': {label: 'A', key: 'a'}
};
function shortcutFor(el) {
  if (el.dataset.act === 'close') return {label: 'Esc'};
  if (el.dataset.act === 'go') {
    const key = NAV_SHORTCUTS[el.dataset.to];
    return key ? {label: key} : null;
  }
  if (el.closest('form[data-form="settings"]')) return ACTION_SHORTCUTS['save-settings'];
  if (el.dataset.act === 'new-cust') return ACTION_SHORTCUTS['new-customer'];
  if (el.dataset.act === 'transaction-method') {
    return ACTION_SHORTCUTS['pay-' + el.dataset.method.toLowerCase()];
  }
  if (el.dataset.act) return ACTION_SHORTCUTS[el.dataset.act];
  if (['posq', 'pq', 'cq', 'iq', 'eq'].includes(el.dataset.in)) return {label: '/'};
  return null;
}
function addShortcutHints(root = document) {
  const elements = [];
  if (root.nodeType === 1 && root.matches('[data-act], form[data-form="settings"] button, input[data-in]')) elements.push(root);
  elements.push(...$$('[data-act], form[data-form="settings"] button, input[data-in]', root));
  elements.forEach(el => {
    const shortcut = shortcutFor(el);
    if (!shortcut) return;
    const target = el.matches('input[data-in]') ? el.closest('.search') : el;
    if (!target || target.querySelector('.shortcut-hint')) return;
    const hint = document.createElement('kbd');
    hint.className = 'shortcut-hint';
    hint.textContent = shortcut.label;
    target.append(hint);
    el.setAttribute('aria-keyshortcuts', shortcut.label.replace('Esc', 'Escape'));
    el.title = el.title ? `${el.title} (${shortcut.label})` : `Shortcut: ${shortcut.label}`;
  });
}
const shortcutObserver = new MutationObserver(records => {
  records.forEach(record => record.addedNodes.forEach(node => {
    if (node.nodeType === 1) addShortcutHints(node);
  }));
});
shortcutObserver.observe(document.body, {childList: true, subtree: true});
function renderNav() {
  $('#nav').innerHTML = `<div class="brand">${esc(S.settings.business_name || 'StockBill')}<small>StockBill</small></div>` +
    Object.entries(VIEWS).map(([id, v]) =>
      `<button data-act="go" data-to="${id}" ${id === S.view || (S.view === 'billing' && id === 'dashboard') ? 'class="active" aria-current="page"' : ''}>${ic(v.icon)}<span>${v.label}</span></button>`).join('') +
    `<button data-act="logout"><span>Log out</span></button>`;
}
actions.go = el => { closeModal(); location.hash = '#/' + el.dataset.to; };
actions.close = () => closeModal();
actions.logout = el => {
  if (el && el.dataset && el.dataset.kb === '1') {
    delete el.dataset.kb;
    if (!confirm('Log out of StockBill?')) return;
  }
  return api('/logout', {method: 'POST', body: {}}).catch(err => {
    toast(`Could not record sign out: ${err.message}`, 'err');
  }).finally(() => {
  closeModal();
  showLogin(true);
  });
};
actions['new-bill'] = () => {
  closeModal();
  if (S.view === 'billing') {
    $('#pos-q').focus();
    return;
  }
  S.focusPos = true; location.hash = '#/billing';
};
let renderToken = 0;
async function render() {
  const id = (location.hash.match(/^#\/(\w+)/) || [])[1];
  S.view = (VIEWS[id] || id === 'billing') ? id : 'dashboard';
  renderNav();
  $('#main').classList.toggle('transaction-main', S.view === 'billing');
  const token = ++renderToken;
  const fn = {dashboard: vDashboard, billing: vBilling, products: vProducts, customers: vCustomers, invoices: vInvoices, accounts: vAccounts, settings: vSettings}[S.view];
  try {
    const html = await fn();
    if (token !== renderToken) return;
    const showFy = ['dashboard', 'invoices', 'accounts'].includes(S.view);
    $('#main').innerHTML = (showFy ? financialYearControl() : '') + html;
    if (S.view === 'settings' && S.settingsSection === 'mobile') loadMobileAccessQr();
    if (S.view === 'settings' && S.settingsSection === 'data') loadActivityLog();
    if (S.view === 'billing') { renderPosList(); renderBill(); }
    if (S.view === 'invoices') refreshInvoiceList();
    if (S.focusPos && S.view === 'billing') { S.focusPos = false; $('#pos-q').focus(); }
  } catch (err) { toast(err.message, 'err'); }
}
window.addEventListener('hashchange', () => {
  if (!location.hash.startsWith('#/billing')) clearUpiQr();
  window.scrollTo(0, 0); render();
});

/* ================= DASHBOARD ================= */
async function vDashboard() {
  const d = await api('/dashboard' + financialYearQuery());
  const compact = new Intl.NumberFormat('en-IN', {notation: 'compact', maximumFractionDigits: 1});
  const max = Math.max(1, ...d.week.map(w => w.total));
  const cur = S.settings.currency || '\u20b9';
  const first = S.products.length === 0 ? `<div class="card" style="margin-bottom:16px"><h2>Set up your shop</h2>
      <p class="muted">Add your items with prices and stock, then start billing. In Settings you can add your shop name, address and GSTIN so they print on every invoice.</p>
      <p style="margin-top:12px"><button class="btn" data-act="go" data-to="products">Add your first item</button></p></div>` : '';
  const yearLabel = S.financialYear === 'all' ? 'All years' : financialYearLabel(S.financialYear);
  return `<header class="page-head"><div><h1>${yearLabel}</h1><p class="muted">Sales, invoices, and top items for the selected period</p></div>
      <button class="btn gold" data-act="new-bill">${ic('plus')} New transaction</button></header>${first}
    <section class="tiles">
      <div class="tile"><span class="muted">Sales in ${yearLabel}</span><b class="num">${fmtMoney(d.year_sales)}</b></div>
      <div class="tile"><span class="muted">Invoices in ${yearLabel}</span><b class="num">${d.year_count}</b></div>
      <div class="tile"><span class="muted">To collect in ${yearLabel}</span><b class="num">${fmtMoney(d.outstanding)}</b></div>
      <div class="tile"><span class="muted">Stock at cost</span><b class="num">${fmtMoney(d.stock_cost)}</b><span class="muted">${d.item_count} items, sells for ${cur}${compact.format(d.stock_retail)}</span></div>
    </section>
    <section class="grid2">
      <div class="card"><h2>Last 7 days</h2><div class="bars num">${d.week.map((w, i) =>
        `<div class="bar ${i === 6 ? 'today' : ''}" title="${esc(w.date)}: ${esc(fmtMoney(w.total))}"><em>${w.total ? compact.format(w.total) : ''}</em><i style="height:${Math.max(2, w.total / max * 100 * 0.78)}%"></i>${w.label}</div>`).join('')}</div></div>
      <div class="card"><h2>Running low</h2>${d.low_stock.length ? d.low_stock.map(p =>
        `<button class="mini" data-act="stock" data-id="${p.id}"><span>${esc(p.name)}</span><span class="badge ${p.stock <= 0 ? 'bad' : 'warn'}">${p.stock <= 0 ? 'Out of stock' : fmtQty(p.stock) + ' ' + esc(p.unit) + ' left'}</span></button>`).join('')
        : '<p class="muted">Nothing is running low.</p>'}</div>
      <div class="card"><h2>Recent bills</h2>${d.recent.length ? d.recent.map(i =>
        `<button class="mini" data-act="open-inv" data-id="${i.id}"><span><b>${esc(i.number)}</b> <span class="muted">${esc(i.customer.name)}</span></span><span class="num">${fmtMoney(i.grand_total)} ${statusBadge(i.status)}</span></button>`).join('')
        : '<p class="muted">No bills yet. Your first bill will show up here.</p>'}</div>
      <div class="card"><h2>Best sellers in ${yearLabel}</h2>${d.top.length ? d.top.map(t =>
        `<div class="mini"><span>${esc(t.name)} <span class="muted">${fmtQty(t.qty)} ${esc(t.unit)}</span></span><b class="num">${fmtMoney(t.revenue)}</b></div>`).join('')
        : '<p class="muted">Sales will be ranked here once you start billing.</p>'}</div>
    </section>`;
}

/* ================= BILLING ================= */
async function vBilling() {
  return `<header class="page-head"><h1>New transaction</h1></header>
    <p class="muted keyboard-help">Shortcuts: F2 confirm bill · F3 clear all · F5 cash · F6 UPI · F7 credit. Search items and press Enter to add an exact SKU match.</p>
    <div class="pos">
      <section id="bill" class="pos-bill"></section>
      <section class="pos-items">
        <div class="search">${ic('search')}<input id="pos-q" data-in="posq" placeholder="Search by name or SKU, press Enter to add" autocomplete="off" value="${esc(S.posQuery)}" aria-label="Search items"></div>
        <div id="pos-list" class="pos-grid"></div>
      </section>
    </div>`;
}
function renderPosList() {
  const el = $('#pos-list'); if (!el) return;
  const list = S.products.filter(p => p.active && matches(p, S.posQuery));
  el.innerHTML = list.length ? list.map(p => {
    const out = !S.settings.allow_negative_stock && p.stock <= 0;
    return `<button class="pcard ${out ? 'out' : ''}" data-act="add" data-id="${p.id}"><b>${esc(p.name)}</b><small>${esc(p.category || p.sku)}</small>
      <span class="pr num">${fmtMoney(p.price)}</span><small>${out ? 'Out of stock' : fmtQty(p.stock) + ' ' + esc(p.unit) + ' in stock'}</small></button>`;
  }).join('') : `<div class="empty" style="grid-column:1/-1">${S.products.length ? 'No items match your search.' : 'No items yet. Add items first, then come back to bill them.'}
      ${S.products.length ? '' : `<br><button class="btn" data-act="go" data-to="products">Add items</button>`}</div>`;
}
inputs.posq = el => { S.posQuery = el.value; renderPosList(); };
document.addEventListener('keydown', e => {
  const typing = e.target.matches('input, textarea, select, [contenteditable="true"]');
  const modified = e.ctrlKey || e.metaKey || e.altKey || e.shiftKey;
  if (e.key === 'Escape' && $('#dlg').open && !$('#dlg').dataset.locked) {
    e.preventDefault(); closeModal(); return;
  }
  if (!typing && !modified && !$('#dlg').open && /^[1-6]$/.test(e.key)) {
    e.preventDefault(); location.hash = '#/' + Object.keys(VIEWS)[Number(e.key) - 1]; return;
  }
  if (!typing && !modified && !$('#dlg').open && e.key === '/') {
    const selectors = {products: '[data-in="pq"]', customers: '[data-in="cq"]', invoices: '[data-in="iq"]', accounts: '[data-in="eq"]'};
    const search = S.view === 'billing' ? $('#pos-q') : selectors[S.view] ? $(selectors[S.view]) : null;
    if (search) { e.preventDefault(); search.focus(); search.select(); }
    return;
  }
  for (const [action, shortcut] of Object.entries(ACTION_SHORTCUTS)) {
    const keyMatches = e.key.toLowerCase() === shortcut.key;
    if (e.repeat || !keyMatches || modified || (typing && !shortcut.allowTyping)) continue;
    if (shortcut.dialog && !$('#dlg').open) continue;
    if (shortcut.billing && (S.view !== 'billing' || $('#dlg').open)) continue;
    if (shortcut.global && $('#dlg').open) continue;
    const targetAction = action === 'new-customer' && S.view === 'billing' ? 'new-cust' : action;
    const candidates = action === 'save-settings'
      ? $$('form[data-form="settings"] button:not([type="button"])')
      : shortcut.method
        ? $$(`[data-act="transaction-method"][data-method="${shortcut.method}"]`)
      : $$(`[data-act="${targetAction}"]`);
    const button = candidates.find(el => !el.disabled && !el.hidden && el.getClientRects().length);
    if (!button && !shortcut.global) continue;
    e.preventDefault();
    if (button) {
      if (action === 'logout') button.dataset.kb = '1';
      button.click();
    } else guard(actions[action]());
    return;
  }
  if (e.key !== 'Enter' || e.target.id !== 'pos-q') return;
  const q = e.target.value.trim().toLowerCase(); if (!q) return;
  const act = S.products.filter(p => p.active);
  const exact = act.find(p => p.sku.toLowerCase() === q);
  const list = exact ? [exact] : act.filter(p => matches(p, q));
  if (list.length === 1) { addToCart(list[0].id); e.target.value = ''; S.posQuery = ''; renderPosList(); }
  else toast(list.length ? 'Several items match. Tap the one you want.' : 'No item found for that search.', 'err');
});
function addToCart(pid) {
  const p = S.products.find(x => x.id === pid); if (!p || !p.active) return;
  const line = S.cart.find(l => l.product_id === pid);
  const inCart = line ? line.qty : 0;
  let add = 1;
  if (!S.settings.allow_negative_stock) {
    const left = p.stock - inCart;
    if (left <= 0) return toast(`${p.name} is out of stock`, 'err');
    add = Math.min(1, left);
  }
  if (line) line.qty = Math.round((line.qty + add) * 1000) / 1000;
  else S.cart.push({product_id: p.id, name: p.name, sku: p.sku, unit: p.unit, qty: add, price: p.price, tax_rate: p.tax_rate, stock: p.stock});
  saveCart(); renderBill(); renderNav();
  if (window.matchMedia('(max-width:1000px)').matches) toast(`Added ${p.name}`, 'ok');
}
actions.add = el => addToCart(+el.dataset.id);
actions.inc = el => { const l = S.cart[+el.dataset.i]; if (!l) return; l.qty = Math.round((l.qty + 1) * 1000) / 1000; clampQty(l); saveCart(); renderBill(); };
actions.dec = el => { const l = S.cart[+el.dataset.i]; if (!l) return; l.qty = Math.max(0, Math.round((l.qty - 1) * 1000) / 1000); if (l.qty <= 0) S.cart.splice(+el.dataset.i, 1); saveCart(); renderBill(); renderNav(); };
actions['rm-line'] = el => { S.cart.splice(+el.dataset.i, 1); saveCart(); renderBill(); renderNav(); };
actions['clear-cart'] = () => { if (!confirm('Remove all items from this bill?')) return; S.cart = []; saveCart(); renderBill(); renderNav(); };
function clampQty(l) {
  if (!S.settings.allow_negative_stock && l.qty > l.stock) { l.qty = l.stock; toast(`Only ${fmtQty(l.stock)} ${l.unit} of ${l.name} in stock`, 'err'); }
}
function calcCart() {
  let gross = 0, taxable = 0, tax = 0;
  const lines = S.cart.map(l => {
    const g = r2(l.qty * l.price), t = r2(g * l.tax_rate / 100);
    gross += g; taxable += g; tax += t; return r2(g + t);
  });
  const raw = r2(taxable + tax);
  const grand = S.settings.round_off ? Math.round(raw) : raw;
  return {lines, gross: r2(gross), tax: r2(tax), round: r2(grand - raw), grand};
}
function renderBill() {
  const el = $('#bill'); if (!el) return;
  const c = calcCart(), cur = S.pay;
  const custOpts = '<option value="">Walk-in customer (no saved customer)</option>' + S.customers.map(x =>
    `<option value="${x.id}" ${String(x.id) === String(S.cartCustomer) ? 'selected' : ''}>${esc(x.name)}${x.phone ? ' (' + esc(x.phone) + ')' : ''}</option>`).join('');
  const lines = S.cart.map((l, i) => `<div class="line">
      <div class="l-top"><b>${esc(l.name)}</b><button class="icon-btn" data-act="rm-line" data-i="${i}" aria-label="Remove ${esc(l.name)}">${ic('x')}</button></div>
      <div class="l-mid">
        <div class="stepper"><button data-act="dec" data-i="${i}" aria-label="Less">&minus;</button>
          <input class="num" inputmode="decimal" data-in="qty" data-i="${i}" value="${l.qty}" aria-label="Quantity"><button data-act="inc" data-i="${i}" aria-label="More">+</button></div>
        <span class="muted">at</span>
        <b class="price num" aria-label="Price per ${esc(l.unit)}">${fmtMoney(l.price)}</b>
        <b class="l-total num" id="lt-${i}">${fmtMoney(c.lines[i])}</b></div>
      <div class="l-sub muted">per ${esc(l.unit)}, tax ${l.tax_rate}% added</div></div>`).join('');
  el.innerHTML = `<div class="receipt">
    <div class="rc-head"><h2>Current bill</h2>${S.cart.length ? '<button class="link" data-act="clear-cart">Clear all</button>' : ''}</div>
    <div class="custbar"><label class="f"><span>Customer (optional for walk-in sales)</span>
      <select data-ch="cust" aria-label="Customer">${custOpts}</select></label>
      <button class="btn ghost sm" data-act="new-cust">${ic('plus')} New</button></div>
    <div class="lines">${S.cart.length ? lines : '<p class="empty">Tap an item to add it to the bill.</p>'}</div>
    ${S.cart.length ? `<dl class="totals num">
      <div><dt>Subtotal</dt><dd id="t-gross">${fmtMoney(c.gross)}</dd></div>
      <div><dt>Tax</dt><dd id="t-tax">${fmtMoney(c.tax)}</dd></div>
      ${S.settings.round_off ? `<div><dt>Round off</dt><dd id="t-round">${fmtMoney(c.round)}</dd></div>` : ''}
      <div class="grand"><dt>Total</dt><dd id="t-grand">${fmtMoney(c.grand)}</dd></div></dl>
    <div class="pay">
      <div class="chips" role="group" aria-label="Payment method">
        ${PAY_METHODS.map(m => [m, m]).concat([['credit', 'Credit']]).map(([m, t]) =>
          `<button class="chip ${(m === 'credit' ? cur.mode === 'credit' : cur.mode !== 'credit' && cur.method === m) ? 'on' : ''}" data-act="transaction-method" data-method="${m}">${t}</button>`).join('')}</div>
      ${cur.method === 'UPI' && cur.mode !== 'credit' ? `<div class="upi-qr" aria-live="polite">
        <img id="upi-qr-image" alt="UPI payment QR for ${esc(fmtMoney(cur.mode === 'part' ? num(cur.amount) : c.grand))}" hidden>
        <div class="upi-qr-copy"><b>Scan to pay ${fmtMoney(cur.mode === 'part' ? num(cur.amount) : c.grand)}</b>
          <p class="muted">${esc(S.settings.upi_id || 'UPI ID not set')}</p><p class="muted" id="upi-qr-message"></p></div>
      </div>` : ''}
      ${cur.mode !== 'credit' ? `<button class="chip ${cur.mode === 'part' ? 'on' : ''}" data-act="part-payment">${cur.mode === 'part' ? 'Part payment on' : 'Record part payment'}</button>` : '<p class="muted">Credit bills require a saved customer and will be added to their pending bills.</p>'}
      ${cur.mode === 'part' ? `<label class="f"><span>Amount received by ${esc(cur.method)}</span><input inputmode="decimal" data-in="paid" value="${esc(cur.amount)}" placeholder="0.00" required></label>` : ''}
      <label class="f"><span>Note</span><input data-in="notes" maxlength="200" placeholder="Optional" value="${esc(cur.notes)}"></label>
    </div>
    <button class="btn gold lg block" id="save-btn" data-act="save-bill">Confirm bill for ${fmtMoney(c.grand)}</button>` : ''}
  </div>`;
  if (S.cart.length && cur.method === 'UPI' && cur.mode !== 'credit') {
    refreshUpiQr(cur.mode === 'part' ? num(cur.amount) : c.grand);
  } else {
    clearUpiQr();
  }
}
function refreshTotals() {
  const c = calcCart(), set = (id, v) => { const e = $('#' + id); if (e) e.textContent = v; };
  c.lines.forEach((v, i) => set('lt-' + i, fmtMoney(v)));
  set('t-gross', fmtMoney(c.gross)); set('t-tax', fmtMoney(c.tax));
  set('t-round', fmtMoney(c.round)); set('t-grand', fmtMoney(c.grand)); set('save-btn', 'Confirm bill for ' + fmtMoney(c.grand));
  if (S.pay.method === 'UPI' && S.pay.mode !== 'credit') {
    refreshUpiQr(S.pay.mode === 'part' ? num(S.pay.amount) : c.grand);
    const label = $('#upi-qr-image');
    if (label) label.alt = `UPI payment QR for ${fmtMoney(S.pay.mode === 'part' ? num(S.pay.amount) : c.grand)}`;
    const amount = $('.upi-qr-copy b');
    if (amount) amount.textContent = `Scan to pay ${fmtMoney(S.pay.mode === 'part' ? num(S.pay.amount) : c.grand)}`;
  }
}
inputs.qty = (el, e) => { const l = S.cart[+el.dataset.i]; if (!l) return; l.qty = Math.max(0, num(el.value)); clampQty(l); saveCart(); refreshTotals(); };
inputs.paid = el => { S.pay.amount = el.value; refreshUpiQr(num(S.pay.amount)); };
inputs.notes = el => { S.pay.notes = el.value; };
changes.cust = el => { S.cartCustomer = el.value; };
changes.method = el => { S.pay.method = el.value; };
actions['transaction-method'] = el => {
  if (el.dataset.method === 'credit') {
    S.pay.mode = 'credit';
  } else {
    S.pay.method = el.dataset.method;
    if (S.pay.mode === 'credit') S.pay.mode = 'full';
  }
  renderBill();
};
actions['part-payment'] = () => { S.pay.mode = S.pay.mode === 'part' ? 'full' : 'part'; renderBill(); };
actions['new-cust'] = () => customerForm(null, true);
actions['save-bill'] = async el => {
  if (!S.cart.length) return toast('Add at least one item', 'err');
  if (S.cart.some(l => !(l.qty > 0))) return toast('Every item needs a quantity above zero', 'err');
  const customer = S.customers.find(c => String(c.id) === String(S.cartCustomer));
  if (S.pay.mode === 'credit' && !customer) {
    toast('Choose a saved customer for a credit transaction', 'err');
    $('[data-ch="cust"]')?.focus();
    return;
  }
  if (customer && !customer.phone) {
    toast('Add a phone number to the selected customer before billing', 'err');
    $('[data-ch="cust"]')?.focus();
    return;
  }
  const c = calcCart();
  const paid = S.pay.mode === 'full' ? c.grand : (S.pay.mode === 'credit' ? 0 : num(S.pay.amount));
  if (S.pay.mode === 'part' && !(paid > 0 && paid <= c.grand)) {
    toast('Enter a part-payment amount above zero and no more than the total', 'err');
    $('[data-in="paid"]')?.focus();
    return;
  }
  if (paid < c.grand && !customer) {
    toast('Choose a saved customer for an unpaid or part-paid bill', 'err');
    $('[data-ch="cust"]')?.focus();
    return;
  }
  el.disabled = true;
  try {
    const inv = await api('/invoices', {method: 'POST', body: {
      customer_id: S.cartCustomer || null, paid,
      payment_method: S.pay.mode === 'credit' ? 'Credit' : S.pay.method, notes: S.pay.notes,
      items: S.cart.map(l => ({product_id: l.product_id, qty: l.qty}))}});
    S.cart = []; S.cartCustomer = ''; S.pay = {mode: 'full', amount: '', method: 'Cash', notes: ''}; saveCart();
    await Promise.all([refreshProducts(), refreshCustomers()]);
    toast(`Saved ${inv.number}`, 'ok');
    await render(); showInvoice(inv);
  } finally { el.disabled = false; }
};

/* ================= ITEMS ================= */
async function vProducts() {
  return `<header class="page-head"><div><h1>Items</h1><p class="muted">${S.products.filter(p => p.active).length} active items</p></div>
      <button class="btn" data-act="new-product">${ic('plus')} Add item</button></header>
    <div class="toolbar"><div class="search">${ic('search')}<input data-in="pq" value="${esc(S.q.products)}" placeholder="Search by name, SKU or category" aria-label="Search items"></div>
      <button class="chip ${S.lowOnly ? 'on' : ''}" data-act="toggle-low">Low stock only</button>
      <button class="chip ${S.archived ? 'on' : ''}" data-act="toggle-archived">Archived</button></div>
    <div class="list" id="prod-list">${productRows()}</div>`;
}
function productRows() {
  const rows = S.products.filter(p => p.active === !S.archived && matches(p, S.q.products) && (!S.lowOnly || p.stock <= p.low_stock));
  if (!rows.length) return `<div class="empty">${S.products.length ? 'No items match.' : 'No items yet. Add your first item to start billing.'}${S.products.length ? '' : '<br><button class="btn" data-act="new-product">Add item</button>'}</div>`;
  return rows.map(p => `<div class="row prod ${p.active ? '' : 'archived'}">
    <div class="r-main"><b>${esc(p.name)}</b><span class="muted">${esc(p.sku)}${p.category ? ', ' + esc(p.category) : ''}</span></div>
    <div class="r-price num"><b>${fmtMoney(p.price)}</b> <span class="muted">+${p.tax_rate}% tax</span></div>
    <div class="r-stock">${stockBadge(p)}</div>
    <div class="r-act">${p.active ? `<button class="btn ghost sm" data-act="stock" data-id="${p.id}">Stock</button>` : `<button class="btn ghost sm" data-act="restore-product" data-id="${p.id}">Restore</button>`}
      <button class="btn ghost sm" data-act="edit-product" data-id="${p.id}">Edit</button></div></div>`).join('');
}
const refreshProdList = () => { const el = $('#prod-list'); if (el) el.innerHTML = productRows(); };
inputs.pq = el => { S.q.products = el.value; refreshProdList(); };
actions['toggle-low'] = el => { S.lowOnly = !S.lowOnly; el.classList.toggle('on', S.lowOnly); refreshProdList(); };
actions['toggle-archived'] = el => { S.archived = !S.archived; el.classList.toggle('on', S.archived); refreshProdList(); };
actions['new-product'] = () => productForm();
actions['edit-product'] = el => productForm(S.products.find(p => p.id === +el.dataset.id));
actions['restore-product'] = async el => { await api(`/products/${el.dataset.id}/restore`, {method: 'POST', body: {}}); await refreshProducts(); toast('Item restored', 'ok'); render(); };
function productForm(p) {
  const isNew = !p; p = p || {name: '', sku: '', category: '', unit: 'pcs', price: '', cost: '', tax_rate: 0, low_stock: 0};
  openModal(isNew ? 'Add item' : 'Edit item', `<form data-form="product" class="stack"><input type="hidden" name="id" value="${p.id || ''}">
    ${field('Name', 'name', p.name, 'required autofocus maxlength="120"')}
    <div class="two">${field('SKU or barcode', 'sku', isNew ? '' : p.sku, isNew ? 'placeholder="Auto if blank"' : 'required maxlength="40"')}${field('Category', 'category', p.category, 'list="cats"')}</div>
    <datalist id="cats">${[...new Set(S.products.map(x => x.category).filter(Boolean))].map(c => `<option value="${esc(c)}">`).join('')}</datalist>
    <div class="two">${field('Selling price', 'price', p.price, 'required inputmode="decimal"')}${field('Cost price', 'cost', p.cost, 'inputmode="decimal"')}</div>
    <div class="two">${field('Tax rate (%)', 'tax_rate', p.tax_rate, 'inputmode="decimal"')}${field('Unit', 'unit', p.unit, 'list="units" maxlength="12"')}</div>
    <datalist id="units">${['pcs', 'kg', 'g', 'L', 'ml', 'pack', 'box', 'dozen', 'm'].map(u => `<option value="${u}">`).join('')}</datalist>
    <div class="two">${field('Alert when stock is at or below', 'low_stock', p.low_stock, 'inputmode="decimal"')}${isNew ? field('Opening stock', 'stock', '', 'inputmode="decimal" placeholder="0"') : ''}</div>
    <div class="dlg-actions"><button class="btn">Save item</button><button type="button" class="btn ghost" data-act="close">Cancel</button>
      ${isNew ? '' : `<button type="button" class="btn danger push" data-act="del-product" data-id="${p.id}">Delete</button>`}</div></form>`);
}
forms.product = async f => {
  const d = Object.fromEntries(new FormData(f)); const id = d.id; delete d.id;
  await api(id ? '/products/' + id : '/products', {method: id ? 'PUT' : 'POST', body: d});
  closeModal(); await refreshProducts(); toast(id ? 'Item saved' : 'Item added', 'ok'); render();
};
actions['del-product'] = async el => {
  if (!confirm('Delete this item? If it appears on past bills it will be archived instead.')) return;
  el.disabled = true;
  try {
    const r = await api('/products/' + el.dataset.id, {method: 'DELETE'});
    S.cart = S.cart.filter(l => l.product_id !== +el.dataset.id); saveCart();
    closeModal(); await refreshProducts(); toast(r.archived ? 'Item archived because it is on past bills' : 'Item deleted', 'ok'); render();
  } finally { el.disabled = false; }
};
actions.stock = async el => {
  const p = S.products.find(x => x.id === +el.dataset.id); if (!p) return;
  const hist = await api(`/stock?product_id=${p.id}&limit=8`);
  openModal('Stock: ' + p.name, `<p style="margin-bottom:12px">In stock now: <b class="num">${fmtQty(p.stock)} ${esc(p.unit)}</b></p>
    <form data-form="stock" class="stack"><input type="hidden" name="product_id" value="${p.id}">
      <div class="chips" role="group" aria-label="Direction"><button type="button" class="chip on" data-act="stock-dir" data-dir="1">Add stock</button><button type="button" class="chip" data-act="stock-dir" data-dir="-1">Remove stock</button></div>
      <input type="hidden" name="dir" value="1">
      <div class="two">${field('Quantity', 'qty', '', 'required inputmode="decimal" autofocus')}
        <label class="f"><span>Reason</span><select name="reason"><option>Purchase or restock</option><option>Customer return</option><option>Damaged or expired</option><option>Stock count correction</option><option>Other</option></select></label></div>
      <button class="btn">Update stock</button></form>
    <h2 style="margin:18px 0 6px">Recent changes</h2>${hist.length ? hist.map(h => `<div class="mini"><span>${esc(h.reason)} <span class="muted">${fmtDay(h.date)}${h.ref ? ', ' + esc(h.ref) : ''}</span></span><b class="num" style="color:${h.change < 0 ? 'var(--danger)' : 'var(--ok)'}">${h.change > 0 ? '+' : ''}${fmtQty(h.change)}</b></div>`).join('') : '<p class="muted">No stock changes yet.</p>'}`);
};
actions['stock-dir'] = el => {
  const f = el.closest('form'); f.elements.dir.value = el.dataset.dir;
  $$('[data-act="stock-dir"]', f).forEach(b => b.classList.toggle('on', b === el));
};
forms.stock = async f => {
  const d = Object.fromEntries(new FormData(f)); const q = num(d.qty);
  if (!(q > 0)) throw new Error('Enter a quantity above zero');
  await api('/stock', {method: 'POST', body: {product_id: d.product_id, change: q * (+d.dir), reason: d.reason}});
  closeModal(); await refreshProducts(); toast('Stock updated', 'ok'); render();
};

/* ================= CUSTOMERS ================= */
async function vCustomers() {
  await refreshCustomers();
  return `<header class="page-head"><div><h1>Customers</h1><p class="muted">${S.customers.length} saved</p></div>
      <button class="btn" data-act="new-customer">${ic('plus')} Add customer</button></header>
    <div class="toolbar"><div class="search">${ic('search')}<input data-in="cq" value="${esc(S.q.customers)}" placeholder="Search by name or phone" aria-label="Search customers"></div></div>
    <div class="list" id="cust-list">${customerRows()}</div>`;
}
function customerRows() {
  const q = S.q.customers.toLowerCase();
  const rows = S.customers.filter(c => !q || `${c.name} ${c.phone}`.toLowerCase().includes(q));
  if (!rows.length) return `<div class="empty">${S.customers.length ? 'No customers match.' : 'No customers yet. Save regulars here to track what they owe.'}</div>`;
  return rows.map(c => `<div class="row cust"><div class="r-main"><b>${esc(c.name)}</b><span class="muted">${esc(c.phone || 'No phone')}${c.address ? ', ' + esc(c.address) : ''}</span></div>
    <div class="num">${c.due > 0
      ? `<span class="badge bad">${fmtMoney(c.due)} total due</span><br><span class="muted">${fmtMoney(c.principal_due)} principal · ${fmtMoney(c.interest_due)} accrued interest</span><br><span class="muted">${Number(c.credit_interest_monthly || 0)}% monthly simple interest on unpaid principal</span>`
      : `<span class="muted">${c.bills} ${c.bills === 1 ? 'bill' : 'bills'}</span>${Number(c.credit_interest_monthly || 0) > 0 ? `<br><span class="muted">${Number(c.credit_interest_monthly)}% monthly simple interest when due</span>` : ''}`}</div>
    <div class="r-act"><button class="btn ghost sm" data-act="cust-bills" data-id="${c.id}">Bills</button>${c.due > 0 && c.phone ? `<a class="btn ghost sm" href="${whatsappWebLink(c.phone, customerReminder(c))}" target="_blank" rel="noopener noreferrer">Remind on WhatsApp</a>` : ''}<button class="btn ghost sm" data-act="edit-customer" data-id="${c.id}">Edit</button></div></div>`).join('');
}
inputs.cq = el => { S.q.customers = el.value; $('#cust-list').innerHTML = customerRows(); };
actions['new-customer'] = () => customerForm();
actions['edit-customer'] = el => customerForm(S.customers.find(c => c.id === +el.dataset.id));
actions['cust-bills'] = el => { S.invCustomer = el.dataset.id; S.invStatus = 'all'; S.q.invoices = ''; location.hash = '#/invoices'; };
function customerForm(c, fromBill = false) {
  const isNew = !c; c = c || {name: '', phone: '', email: '', address: '', gstin: ''};
  openModal(isNew ? 'Add customer' : 'Edit customer', `<form data-form="customer" class="stack"><input type="hidden" name="id" value="${c.id || ''}"><input type="hidden" name="from_bill" value="${fromBill ? '1' : ''}">
    ${field('Name', 'name', c.name, 'required autofocus maxlength="120"')}
    <div class="two">    ${field('Phone', 'phone', c.phone, 'required type="tel" inputmode="tel"')}${field('Email', 'email', c.email, 'type="email"')}</div>
    ${field('Address', 'address', c.address)}${field('GSTIN (optional)', 'gstin', c.gstin, 'maxlength="20"')}
    <div class="dlg-actions"><button class="btn">Save customer</button><button type="button" class="btn ghost" data-act="close">Cancel</button>
      ${isNew ? '' : `<button type="button" class="btn danger push" data-act="del-customer" data-id="${c.id}">Delete</button>`}</div></form>`);
}
forms.customer = async f => {
  const d = Object.fromEntries(new FormData(f)); const id = d.id, fromBill = d.from_bill; delete d.id; delete d.from_bill;
  const saved = await api(id ? '/customers/' + id : '/customers', {method: id ? 'PUT' : 'POST', body: d});
  closeModal(); await refreshCustomers();
  if (fromBill) { S.cartCustomer = String(saved.id); renderBill(); }
  toast('Customer saved', 'ok'); if (S.view === 'customers') render();
};
actions['del-customer'] = async el => {
  if (!confirm('Delete this customer?')) return;
  el.disabled = true;
  try {
    await api('/customers/' + el.dataset.id, {method: 'DELETE'}); closeModal(); await refreshCustomers(); toast('Customer deleted', 'ok'); render();
  } finally { el.disabled = false; }
};

/* ================= INVOICES ================= */
async function vInvoices() {
  const cust = S.customers.find(c => String(c.id) === String(S.invCustomer));
  const yearLabel = S.financialYear === 'all' ? 'All years' : financialYearLabel(S.financialYear);
  return `<header class="page-head"><h1>Invoices</h1><button class="btn ghost" data-act="dl-csv">Download ${yearLabel} CSV</button></header>
    <div class="toolbar"><div class="search">${ic('search')}<input data-in="iq" value="${esc(S.q.invoices)}" placeholder="Search by invoice number or customer" aria-label="Search invoices"></div></div>
    <div class="toolbar chips" id="inv-chips">${[['all', 'All'], ['due', 'Money due'], ['paid', 'Paid'], ['void', 'Void']].map(([k, t]) => `<button class="chip ${S.invStatus === k ? 'on' : ''}" data-act="inv-status" data-s="${k}">${t}</button>`).join('')}
      ${cust ? `<button class="chip on" data-act="inv-clear-cust">Customer: ${esc(cust.name)} &times;</button>` : ''}</div>
    <div class="list" id="inv-list"><div class="empty">Loading&hellip;</div></div>`;
}
async function refreshInvoiceList() {
  const el = $('#inv-list'); if (!el) return;
  const p = new URLSearchParams({q: S.q.invoices, status: S.invStatus, customer_id: S.invCustomer,
    financial_year: S.financialYear});
  S.invoices = await api('/invoices?' + p);
  el.innerHTML = S.invoices.length ? S.invoices.map(i => `<button class="row invr" data-act="open-inv" data-id="${i.id}">
    <b class="a">${esc(i.number)}</b><span class="b">${esc(i.customer.name)}</span><span class="muted c">${fmtDate(i.date)}</span>
    <b class="num d">${fmtMoney(i.grand_total)}${i.status !== 'void' && i.total_due > 0 ? `<br><span class="muted" style="font-weight:500">${fmtMoney(i.total_due)} due</span>` : ''}</b><span class="e">${statusBadge(i.status)}</span></button>`).join('')
    : '<div class="empty">No invoices found.</div>';
}
inputs.iq = debounce(el => { S.q.invoices = el.value; refreshInvoiceList(); });
actions['inv-status'] = el => { S.invStatus = el.dataset.s; $$('#inv-chips [data-s]').forEach(b => b.classList.toggle('on', b === el)); refreshInvoiceList(); };
actions['inv-clear-cust'] = () => { S.invCustomer = ''; render(); };
actions['dl-csv'] = () => download('/export/invoices.csv' + financialYearQuery(), 'invoices.csv');
actions['open-inv'] = async el => showInvoice(await api('/invoices/' + el.dataset.id));

function invoiceHTML(inv) {
  const s = S.settings, c = inv.customer;
  return `<article class="inv">
    <div class="inv-top"><div><h3>${esc(s.business_name)}</h3>${s.address ? `<p>${esc(s.address)}</p>` : ''}${s.phone ? `<p>Phone ${esc(s.phone)}</p>` : ''}${s.gstin ? `<p>GSTIN ${esc(s.gstin)}</p>` : ''}</div>
      <div class="inv-meta"><p>Invoice</p><b>${esc(inv.number)}</b><p>${fmtDate(inv.date)}</p>${inv.status === 'void' ? '<span class="void-mark">VOID</span>' : ''}</div></div>
    <div class="inv-to"><div><p>Billed to</p><b>${esc(c.name)}</b>${c.phone ? `<p>${esc(c.phone)}</p>` : ''}${c.address ? `<p>${esc(c.address)}</p>` : ''}${c.gstin ? `<p>GSTIN ${esc(c.gstin)}</p>` : ''}</div></div>
    <div class="tbl-wrap"><table class="num"><thead><tr><th>Item</th><th>Qty</th><th>Rate</th><th>Tax</th><th>Amount</th></tr></thead><tbody>
      ${inv.items.map(l => `<tr><td>${esc(l.name)}${l.discount_pct ? `<small>${l.discount_pct}% off</small>` : ''}</td><td>${fmtQty(l.qty)} ${esc(l.unit)}</td><td>${fmtMoney(l.price)}</td><td>${l.tax_rate}%</td><td>${fmtMoney(l.total)}</td></tr>`).join('')}
    </tbody></table></div>
    <div class="inv-sum num"><div><span>Subtotal</span><span>${fmtMoney(inv.subtotal)}</span></div>
      ${inv.discount_total ? `<div><span>Discount</span><span>&minus;${fmtMoney(inv.discount_total)}</span></div>` : ''}
      <div><span>Tax</span><span>${fmtMoney(inv.tax_total)}</span></div>
      ${inv.round_off ? `<div><span>Round off</span><span>${fmtMoney(inv.round_off)}</span></div>` : ''}
      <div class="g"><span>Total</span><span>${fmtMoney(inv.grand_total)}</span></div>
      <div><span>Paid</span><span>${fmtMoney(inv.paid)}</span></div>
      ${inv.interest_accrued > 0 ? `<div><span>Credit interest accrued (${S.settings.credit_interest_monthly}% monthly, simple)</span><span>${fmtMoney(inv.interest_accrued)}</span></div>
      <div><span>Interest paid</span><span>${fmtMoney(inv.interest_paid)}</span></div>` : ''}
      ${inv.status !== 'void' && inv.interest_balance > 0 ? `<div><span>Interest outstanding</span><span>${fmtMoney(inv.interest_balance)}</span></div>` : ''}
      ${inv.status !== 'void' && inv.total_due > 0 ? `<div><b>Balance due</b><b>${fmtMoney(inv.total_due)}</b></div>` : ''}</div>
    ${inv.payments.length ? `<p class="inv-pay">Payments: ${inv.payments.map(p => `${fmtMoney(p.amount)} by ${esc(p.method)} on ${fmtDay(p.date)}`).join('; ')}</p>` : ''}
    ${inv.notes ? `<p class="inv-pay">Note: ${esc(inv.notes)}</p>` : ''}
    ${s.footer_note ? `<p class="inv-foot">${esc(s.footer_note)}</p>` : ''}</article>`;
}
function whatsappPhone(phone) {
  let number = String(phone || '').replace(/\D/g, '');
  if (number.length === 10 && S.settings.country_code) number = S.settings.country_code + number;
  return number;
}
function whatsappWebLink(phone, message) {
  const number = whatsappPhone(phone);
  return number ? `https://wa.me/${encodeURIComponent(number)}?text=${encodeURIComponent(message)}` : '';
}
function customerReminder(customer) {
  return `Hello ${customer.name}, a friendly payment reminder from ${S.settings.business_name}. ` +
    `Your pending bill balance is ${fmtMoney(customer.due)} (${fmtMoney(customer.principal_due)} principal and ${fmtMoney(customer.interest_due)} accrued interest)` +
    (Number(customer.credit_interest_monthly) > 0
      ? `. Interest is calculated at ${Number(customer.credit_interest_monthly)}% monthly simple interest on unpaid principal`
      : '') +
    `. Please let us know if you have already paid. Thank you.`;
}
function whatsappLink(inv) {
  const lines = inv.items.map(line =>
    `${line.name} × ${fmtQty(line.qty)} ${line.unit} — ${fmtMoney(line.total)}`).join('\n');
  const due = inv.status !== 'void' && inv.total_due > 0;
  const message = `Hello ${inv.customer.name},\n${S.settings.business_name} — ${inv.status === 'void' ? 'VOID invoice ' : 'invoice '}${inv.number} (${fmtDay(inv.date)})\n` +
    `${lines}\nTotal: ${fmtMoney(inv.grand_total)}\nPaid: ${fmtMoney(inv.paid)}\n` +
    (due ? `Balance due: ${fmtMoney(inv.total_due)}\n` : '') +
    (inv.interest_accrued > 0 ? `Interest accrued: ${fmtMoney(inv.interest_accrued)}\n` : '') +
    `${S.settings.footer_note || 'Thank you for your business!'}`;
  return whatsappWebLink(inv.customer.phone, message);
}
function showInvoice(inv) {
  S.current = inv;
  const wa = whatsappLink(inv), due = inv.status !== 'void' && inv.total_due > 0;
  openModal('Invoice ' + inv.number, invoiceHTML(inv) + `<div class="dlg-actions">
    <button class="btn" data-act="print-inv">${ic('print')} Print</button>
    ${wa ? `<a class="btn ghost" href="${wa}" target="_blank" rel="noopener noreferrer">Send invoice via WhatsApp</a>` : ''}
    ${due ? '<button class="btn ghost" data-act="pay-inv">Record payment</button>' : ''}
    ${inv.status !== 'void' ? '<button class="btn danger push" data-act="void-inv">Void bill</button>' : ''}</div>`, {wide: true});
}
actions['print-inv'] = () => { $('#print-area').innerHTML = invoiceHTML(S.current); window.print(); };
actions['pay-inv'] = () => {
  const inv = S.current;
  openModal('Record payment', `<form data-form="pay" class="stack"><p class="muted">${esc(inv.number)}, total due <b class="num">${fmtMoney(inv.total_due)}</b> (bill principal ${fmtMoney(inv.balance)}, interest ${fmtMoney(inv.interest_balance)})</p>
    <p class="muted">Payments reduce bill principal first, then accrued interest.</p>
    ${field('Amount received', 'amount', inv.total_due, 'required inputmode="decimal" autofocus')}
    <label class="f"><span>Paid by</span><select name="method">${PAY_METHODS.map(m => `<option>${m}</option>`).join('')}</select></label>
    <button class="btn">Save payment</button></form>`);
};
forms.pay = async f => {
  const inv = await api(`/invoices/${S.current.id}/payments`, {method: 'POST', body: Object.fromEntries(new FormData(f))});
  await refreshCustomers(); toast('Payment saved', 'ok'); showInvoice(inv); if (S.view === 'invoices') refreshInvoiceList(); else if (S.view === 'customers') render();
};
actions['void-inv'] = async el => {
  if (!confirm(`Void ${S.current.number}? The items go back into stock and the bill stops counting in your sales.`)) return;
  el.disabled = true;
  try {
    const inv = await api(`/invoices/${S.current.id}/void`, {method: 'POST', body: {}});
    await Promise.all([refreshProducts(), refreshCustomers()]); toast('Bill voided', 'ok'); showInvoice(inv); render();
  } finally { el.disabled = false; }
};

/* ================= SETTINGS ================= */
async function vSettings() {
  const s = S.settings, i = S.info;
  const sections = [
    ['shop', 'Shop details'],
    ['billing', 'Billing & tax'],
    ['security', 'Account & security'],
    ['mobile', 'Mobile access'],
    ['data', 'Data & integrations'],
    ['help', 'Help & support']
  ];
  return `<header class="page-head"><h1>Settings</h1></header>
    <div class="settings-layout">
      <nav class="settings-menu" aria-label="Settings sections">
        ${sections.map(([id, label]) => `<button type="button" data-act="settings-section" data-settings="${id}" ${S.settingsSection === id ? 'class="active" aria-current="page"' : ''}>${label}</button>`).join('')}
      </nav>
      <div class="settings-content">
    <section class="settings-pane" data-settings-pane="shop" ${S.settingsSection !== 'shop' ? 'hidden' : ''}>
    <form class="card stack" data-form="settings"><h2>Shop details</h2>
      ${field('Shop name', 'business_name', s.business_name, 'required')}
      ${field('Address', 'address', s.address)}
      ${field('Phone', 'phone', s.phone, 'type="tel"')}
      ${field('GSTIN', 'gstin', s.gstin)}
      <div class="two">${field('Currency symbol', 'currency', s.currency, 'maxlength="4"')}${field('Invoice number prefix', 'invoice_prefix', s.invoice_prefix, 'maxlength="12"')}</div>
      ${field('Country code for WhatsApp', 'country_code', s.country_code, 'inputmode="numeric" maxlength="4"')}
      ${field('Message at the bottom of invoices', 'footer_note', s.footer_note)}
      <button class="btn">Save shop details</button></form>
    </section>
    <section class="settings-pane" data-settings-pane="billing" ${S.settingsSection !== 'billing' ? 'hidden' : ''}>
    <form class="card stack" data-form="settings"><h2>Billing & tax</h2>
      ${field('UPI ID', 'upi_id', s.upi_id || '', 'maxlength="164" placeholder="name@bank"')}
      ${field('Credit interest (% per month)', 'credit_interest_monthly', s.credit_interest_monthly || 0, 'type="number" inputmode="decimal" min="0" max="100" step="0.01" required')}
      <p class="muted">Simple interest is added monthly on unpaid bill principal. Payments reduce principal first; interest does not compound. This rate applies to existing unpaid credit bills from their invoice dates as well as new credit bills.</p>
      <label class="check"><input type="checkbox" name="round_off" ${s.round_off ? 'checked' : ''}> Round bill totals to the nearest whole amount</label>
      <label class="check"><input type="checkbox" name="allow_negative_stock" ${s.allow_negative_stock ? 'checked' : ''}> Allow billing items that are out of stock</label>
      <button class="btn">Save billing settings</button></form>
    </section>
    <section class="settings-pane stack" data-settings-pane="security" ${S.settingsSection !== 'security' ? 'hidden' : ''}>
    <div class="card stack"><h2>Account sign-in</h2>
      <p class="muted">Desktop sign-in uses an email and password. Passwords must be 8 to 256 characters. Leave the new password fields empty to change only your email.</p>
      <form class="stack" data-form="account">
        ${field('Account email', 'email', i.account_email || '', 'type="email" maxlength="254" autocomplete="username" required')}
        ${field('Current password', 'current_password', '', 'type="password" autocomplete="current-password" required')}
        ${field('New password (optional)', 'new_password', '', 'type="password" minlength="8" maxlength="256" autocomplete="new-password"')}
        ${field('Confirm new password', 'confirm_password', '', 'type="password" minlength="8" maxlength="256" autocomplete="new-password"')}
        <button class="btn">Save account</button>
      </form></div>
    <div class="card stack">
      <div class="rc-head" style="margin-bottom:0"><h2>Password recovery key</h2>
        <span class="badge ${i.recovery_key_configured ? 'ok' : 'warn'}">${i.recovery_key_configured ? 'Configured' : 'Not generated'}</span></div>
      ${i.recovery_key_configured ? `<p class="muted">Last generated: <b>${i.recovery_key_generated_at ? esc(fmtDate(i.recovery_key_generated_at)) : 'Earlier (date not recorded)'}</b></p>` : ''}
      <p class="muted">Keep a printed or saved one-time recovery key to reset your password if you forget it. Generating a new key replaces any previous key.</p>
      <form class="stack" data-form="recovery-key">
        ${field('Current password', 'current_password', '', 'type="password" autocomplete="current-password" required')}
        <button class="btn ghost">${i.recovery_key_configured ? 'Generate new recovery key' : 'Generate recovery key'}</button>
      </form></div>
    </section>
    <section class="settings-pane stack" data-settings-pane="mobile" ${S.settingsSection !== 'mobile' ? 'hidden' : ''}>
    <div class="card stack"><h2>Mobile billing access</h2>
      <p class="muted">${i.mobile_pin_enabled ? 'Mobile billing is protected by its own PIN.' : 'Set a PIN to enable the billing-only mobile page.'} Use 4 to 12 digits.</p>
      <form class="stack" data-form="mobile-pin">
        ${field(i.mobile_pin_enabled ? 'New mobile PIN' : 'Mobile PIN', 'new_pin', '', 'type="password" inputmode="numeric" autocomplete="new-password" minlength="4" maxlength="12" pattern="[0-9]{4,12}" required')}
        ${field('Confirm mobile PIN', 'confirm_pin', '', 'type="password" inputmode="numeric" autocomplete="new-password" minlength="4" maxlength="12" pattern="[0-9]{4,12}" required')}
        <button class="btn">Save mobile PIN</button>
      </form>
      ${i.mobile_pin_enabled ? '<button class="btn danger" data-act="disable-mobile-billing">Disable mobile billing</button>' : ''}
      ${i.lan_url ? `<p>On the same Wi-Fi, open <b style="overflow-wrap:anywhere">${esc(i.lan_url)}/mobile</b> on the phone.</p>` : '<p class="muted">Start StockBill on your Wi-Fi interface to access the mobile page from another device.</p>'}
      ${i.lan_url ? '<div class="stack"><b>Scan to open mobile billing</b><img id="mobile-access-qr" alt="QR code for the StockBill mobile access URL" width="220" height="220" hidden><p id="mobile-access-qr-error" class="muted" role="status"></p></div>' : ''}
      <p class="muted">This page only supports billing; its PIN cannot access the main app APIs. Use only on a trusted private Wi-Fi network: HTTP does not encrypt the PIN, account credentials, or transaction data. Camera scanning requires HTTPS, so on this HTTP page use search, type a SKU/barcode, or connect a keyboard-style scanner.</p></div>
    </section>
    <section class="settings-pane stack" data-settings-pane="data" ${S.settingsSection !== 'data' ? 'hidden' : ''}>
    <div class="card stack"><h2>Your data</h2>
      <p class="muted">Everything is stored in one JSON file on the computer running StockBill. A copy is also kept each day in a backups folder next to it.</p>
      <p style="overflow-wrap:anywhere"><b>Data file:</b> ${esc(i.data_file || '')}</p>
      <div class="chips"><button class="btn ghost" data-act="dl-backup">Download backup</button><button class="btn ghost" data-act="dl-csv">Download invoices CSV</button><button class="btn ghost" data-act="restore-backup">Restore backup</button></div>
      <input type="file" id="restore-file" accept=".json,application/json" hidden></div>
    <div class="card stack"><h2>WhatsApp Web</h2>
      <p class="muted">Link this browser using WhatsApp's official QR code. Open WhatsApp Web, scan the QR code with WhatsApp on your phone, then use the reminder links on customer and invoice bills. Messages open as drafts for you to review and send.</p>
      <p><a class="btn ghost" href="https://web.whatsapp.com/" target="_blank" rel="noopener noreferrer">Open WhatsApp Web to scan QR</a></p></div>
    <div class="card stack">
      <div class="rc-head" style="margin-bottom:0"><div><h2>Activity log</h2><p class="muted">Recent business, security, and technical events from stockbill.log.</p></div>
        <button type="button" class="btn ghost sm" data-act="refresh-activity-log">Refresh</button></div>
      <div class="chips" id="activity-log-cats">${[['all', 'All'], ['business', 'Business'], ['security', 'Security'], ['technical', 'Technical']].map(([k, t]) =>
        `<button type="button" class="chip ${S.activityCategory === k ? 'on' : ''}" data-act="activity-cat" data-cat="${k}">${t}</button>`).join('')}</div>
      <div class="list" id="activity-log-list"><div class="empty">Loading&hellip;</div></div></div>
    </section>
    <section class="settings-pane stack" data-settings-pane="help" ${S.settingsSection !== 'help' ? 'hidden' : ''}>
    <div class="card stack"><h2>Help</h2>
      <h3>Desktop sign-in</h3><p class="muted">Use the email and password created the first time StockBill was opened. Update them in Account &amp; security. Save your one-time recovery key from Account &amp; security so you can use Forgot password on the sign-in screen from this computer.</p>
      <h3>Mobile billing</h3><p class="muted">Connect the phone to the same Wi-Fi as this computer, scan the QR code in Mobile access, then sign in with the mobile PIN. The phone page is limited to creating bills and cannot open shop settings or reports.</p>
      <h3>Connection and scanning</h3><p class="muted">Keep StockBill running while using another device. If the QR link does not connect, confirm both devices are on the same trusted Wi-Fi and that the computer firewall allows StockBill's port. HTTP does not encrypt passwords, PINs, or business data; use HTTPS on networks you do not trust. Camera scanning requires HTTPS and a supported browser; SKU search and keyboard-style scanners also work without camera access.</p></div>
    <div class="card stack"><h2>Support</h2>
      <p class="muted">Contact Chandra for StockBill support.</p>
      <p><a class="btn ghost" href="tel:+919182395594">Call 9182395594</a> <a class="btn ghost" href="https://wa.me/919182395594" target="_blank" rel="noopener noreferrer">Message on WhatsApp</a></p></div>
    </section>
      </div>
    </div>`;
}
actions['settings-section'] = el => {
  S.settingsSection = el.dataset.settings;
  $$('.settings-menu button').forEach(button => {
    const active = button.dataset.settings === S.settingsSection;
    button.classList.toggle('active', active);
    if (active) button.setAttribute('aria-current', 'page');
    else button.removeAttribute('aria-current');
  });
  $$('.settings-pane').forEach(pane => {
    pane.hidden = pane.dataset.settingsPane !== S.settingsSection;
  });
  if (S.settingsSection === 'mobile') loadMobileAccessQr();
  if (S.settingsSection === 'data') loadActivityLog();
};
async function loadActivityLog() {
  const list = $('#activity-log-list');
  if (!list) return;
  list.innerHTML = '<div class="empty">Loading&hellip;</div>';
  try {
    const rows = await api(`/activity-log?category=${encodeURIComponent(S.activityCategory || 'all')}&limit=80`);
    if (!$('#activity-log-list')) return;
    list.innerHTML = rows.length ? rows.map(entry => {
      const cat = String(entry.category || 'technical');
      const cls = cat === 'security' ? 'warn' : (entry.status >= 400 ? 'bad' : 'ok');
      return `<div class="row" style="grid-template-columns:minmax(0,1fr) auto;align-items:start">
        <div class="r-main"><b>${esc(entry.event || '')}</b>${entry.details ? `<span class="muted" style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(entry.details)}</span>` : ''}</div>
        <div class="r-right"><span class="badge ${cls}">${esc(cat)}${entry.status ? ' · ' + esc(entry.status) : ''}</span><br><span class="muted" style="font-size:12.5px">${fmtDate(entry.timestamp)}</span></div>
      </div>`;
    }).join('') : '<div class="empty">No activity log entries for this filter.</div>';
  } catch (err) {
    if ($('#activity-log-list')) list.innerHTML = `<div class="empty">${esc(err.message)}</div>`;
  }
}
actions['refresh-activity-log'] = () => loadActivityLog();
actions['activity-cat'] = el => {
  S.activityCategory = el.dataset.cat || 'all';
  $$('#activity-log-cats [data-cat]').forEach(b => b.classList.toggle('on', b === el));
  loadActivityLog();
};
forms.settings = async f => {
  const fd = new FormData(f), d = Object.fromEntries(fd);
  if (f.elements.namedItem('round_off')) d.round_off = fd.has('round_off');
  if (f.elements.namedItem('allow_negative_stock')) d.allow_negative_stock = fd.has('allow_negative_stock');
  S.settings = await api('/settings', {method: 'PUT', body: d});
  document.title = S.settings.business_name + ' | StockBill'; renderNav(); toast('Settings saved', 'ok');
};
forms.account = async f => {
  const data = Object.fromEntries(new FormData(f));
  if (!!data.new_password !== !!data.confirm_password) {
    throw new Error('Enter and confirm the new password');
  }
  if (data.new_password && data.new_password !== data.confirm_password) {
    throw new Error('New password and confirmation do not match');
  }
  if (!data.new_password) {
    delete data.new_password;
    delete data.confirm_password;
  }
  const result = await api('/account', {method: 'POST', body: data});
  S.info.account_email = result.account_email;
  sessionToken = result.session_token;
  toast('Account updated', 'ok');
  render();
};
let pendingRecoveryKey = '';
function showRecoveryKeyModal(key, reason = 'created') {
  pendingRecoveryKey = key;
  const heading = reason === 'reset'
    ? 'Password reset — save your new recovery key'
    : reason === 'rotated'
      ? 'New recovery key'
      : 'Account created — save your recovery key';
  openModal(heading, `<div class="stack">
    <p class="muted">This one-time key can reset your account password from this computer if you forget it. It is shown only once and replaced each time it is used.</p>
    <div style="padding:14px;border:2px dashed var(--ink);border-radius:10px;background:var(--paper);text-align:center;font:800 20px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;letter-spacing:.08em;user-select:all">${esc(key)}</div>
    <div class="chips">
      <button type="button" class="btn ghost" data-act="copy-recovery-key">Copy key</button>
      <button type="button" class="btn ghost" data-act="print-recovery-key">${ic('print')} Print recovery card</button>
    </div>
    <label class="check"><input type="checkbox" id="recovery-saved-check" data-ch="recovery-saved"> I have saved or printed this recovery key in a safe place</label>
    <div class="dlg-actions"><button type="button" class="btn" id="recovery-done-btn" data-act="ack-recovery-key" disabled>Done</button></div>
  </div>`, {locked: true});
}
changes['recovery-saved'] = el => {
  const btn = $('#recovery-done-btn');
  if (btn) btn.disabled = !el.checked;
};
actions['copy-recovery-key'] = async () => {
  if (!pendingRecoveryKey) return;
  try {
    await navigator.clipboard.writeText(pendingRecoveryKey);
    toast('Recovery key copied', 'ok');
  } catch (_) {
    toast('Select and copy the key manually', 'err');
  }
};
actions['print-recovery-key'] = () => {
  if (!pendingRecoveryKey) return;
  $('#print-area').innerHTML = `<article class="inv" style="max-width:520px;margin:20px auto;padding:20px;border:1px solid #999;border-radius:10px">
    <h2>${esc(S.settings.business_name || 'StockBill')} — Account Recovery Key</h2>
    <p class="muted" style="margin:8px 0">Account: <b>${esc(S.info.account_email || '')}</b></p>
    <p class="muted" style="margin:8px 0">Generated: ${esc(fmtDate(S.info.recovery_key_generated_at || new Date().toISOString().slice(0, 19).replace('T', ' ')))}</p>
    <div style="margin:16px 0;padding:14px;border:2px dashed #14303A;text-align:center;font:800 22px/1.4 ui-monospace,monospace;letter-spacing:.08em">${esc(pendingRecoveryKey)}</div>
    <p class="muted">Keep this paper in a safe place. Anyone with this key on the StockBill computer can reset the account password. It works once and is replaced after use.</p>
  </article>`;
  window.print();
};
actions['ack-recovery-key'] = () => {
  pendingRecoveryKey = '';
  $('#dlg').dataset.locked = '';
  closeModal();
};
forms['recovery-key'] = async f => {
  const data = Object.fromEntries(new FormData(f));
  const result = await api('/recovery-key', {method: 'POST', body: data});
  S.info.recovery_key_configured = true;
  S.info.recovery_key_generated_at = result.recovery_key_generated_at || '';
  recoveryKeyConfigured = true;
  await render();
  showRecoveryKeyModal(result.recovery_key, 'rotated');
};
forms['mobile-pin'] = async f => {
  const data = Object.fromEntries(new FormData(f));
  if (data.new_pin !== data.confirm_pin) throw new Error('Mobile PIN and confirmation do not match');
  await api('/mobile-pin', {method: 'POST', body: {new_pin: data.new_pin}});
  S.info.mobile_pin_enabled = true;
  toast('Mobile billing PIN saved', 'ok');
  render();
};
actions['disable-mobile-billing'] = async el => {
  if (!confirm('Disable access to the mobile billing page?')) return;
  el.disabled = true;
  try {
    await api('/mobile-pin', {method: 'POST', body: {disable: true}});
    S.info.mobile_pin_enabled = false;
    toast('Mobile billing access disabled', 'ok');
    render();
  } finally { el.disabled = false; }
};
actions['dl-backup'] = () => download('/export/backup.json', `stockbill-backup-${new Date().toISOString().slice(0, 10)}.json`);
actions['restore-backup'] = () => {
  const input = $('#restore-file');
  if (!input) return;
  input.value = '';
  input.onchange = async () => {
    const file = input.files && input.files[0];
    if (!file) return;
    if (!confirm('Restore data from this backup file? Your current items, customers, invoices, expenses, and shop settings will be replaced (a .bak copy is saved first).')) return;
    try {
      const parsed = JSON.parse(await file.text());
      const res = await api('/backup/restore', {method: 'POST', body: parsed});
      S.cart = []; saveCart();
      await loadAll();
      toast(`Backup restored (${res.invoices} invoices, ${res.products} items)`, 'ok');
      render();
    } catch (err) {
      toast(err.message || 'Could not restore backup', 'err');
    }
  };
  input.click();
};
/* ================= ACCOUNTS ================= */
async function vAccounts() {
  const [summary, expenses] = await Promise.all([
    api('/accounts' + financialYearQuery()), api('/expenses' + financialYearQuery())
  ]);
  S.expenses = expenses;
  const yearLabel = S.financialYear === 'all' ? 'all years' : financialYearLabel(S.financialYear);
  const flowRows = (values, empty) => Object.entries(values).length
    ? Object.entries(values).sort((a, b) => b[1] - a[1]).map(([method, amount]) =>
      `<div class="mini"><span>${esc(method)}</span><b class="num">${fmtMoney(amount)}</b></div>`).join('')
    : `<p class="muted">${empty}</p>`;
  const creditRows = summary.credit_customers.length
    ? summary.credit_customers.map(customer => `<div class="row credit-row">
      <div class="r-main credit-customer"><b>${esc(customer.name)}</b><span class="muted">${esc(customer.phone || 'No phone')}</span></div>
      <div class="muted credit-detail">Principal ${fmtMoney(customer.principal_due)} · Interest ${fmtMoney(customer.interest_due)} · ${Number(customer.credit_interest_monthly || 0)}% monthly</div>
      <b class="num r-right credit-total">${fmtMoney(customer.total_due)}</b>
      <div class="r-act"><button class="btn ghost sm" data-act="cust-bills" data-id="${customer.id}">Bills</button></div>
    </div>`).join('')
    : '<div class="empty">No outstanding customer credit.</div>';
  return `<header class="page-head"><div><h1>Accounts</h1><p class="muted">Financial summary and expenses for ${yearLabel}</p></div>
      <div class="chips"><button class="btn ghost" data-act="prepare-wa-reminders">Prepare WhatsApp reminders</button><button class="btn ghost" data-act="dl-expenses">Export expenses</button><button class="btn" data-act="new-expense">Record expense</button></div></header>
    <section class="tiles">
      <div class="tile"><span class="muted">Cash collected</span><b class="num">${fmtMoney(summary.year_collected)}</b><span class="muted">Payments received during ${yearLabel}</span></div>
      <div class="tile"><span class="muted">Expenses</span><b class="num">${fmtMoney(summary.year_expenses)}</b><span class="muted">${summary.year_expense_count} recorded</span></div>
      <div class="tile"><span class="muted">Net cash movement</span><b class="num">${fmtMoney(summary.year_net_cash)}</b><span class="muted">Collections less recorded expenses</span></div>
      <div class="tile"><span class="muted">Receivables</span><b class="num">${fmtMoney(summary.receivables)}</b><span class="muted">Unpaid balances on invoices in this period</span></div>
      <div class="tile"><span class="muted">Tax billed</span><b class="num">${fmtMoney(summary.year_tax_billed)}</b><span class="muted">Not a filed tax return</span></div>
    </section>
    <section class="grid2">
      <div class="card stack"><div><h2>Income statement</h2><p class="muted">Sales and recorded costs for ${yearLabel}; excludes tax collected.</p></div>
        <div class="mini"><span>Net sales</span><b class="num">${fmtMoney(summary.net_sales)}</b></div>
        <div class="mini"><span>Cost of goods sold</span><b class="num">${fmtMoney(summary.cost_of_goods_sold)}</b></div>
        <div class="mini"><span>Gross profit (recorded costs)</span><b class="num">${fmtMoney(summary.gross_profit)}</b></div>
        <div class="mini"><span>Operating expenses</span><b class="num">${fmtMoney(summary.income_statement_expenses)}</b></div>
        <div class="mini"><b>Net operating profit (recorded costs)</b><b class="num">${fmtMoney(summary.net_operating_profit)}</b></div>
        ${summary.uncosted_sales > 0 ? `<p class="muted">Cost snapshots are missing for older invoice lines representing ${fmtMoney(summary.uncosted_sales)} in sales. Profit shown excludes those unknown costs.</p>` : ''}
        <p class="muted">COGS uses each item's saved cost at sale time for new invoices.</p>
      </div>
      <div class="card stack"><div><h2>Cash flow statement</h2><p class="muted">${yearLabel}: actual payments received and expenses recorded.</p></div>
        <div><h3>Cash received by method</h3>${flowRows(summary.cash_in_by_method, 'No payments received in this period.')}</div>
        <div><h3>Cash paid by method</h3>${flowRows(summary.cash_out_by_method, 'No expenses recorded in this period.')}</div>
        <div class="mini"><b>Net cash movement</b><b class="num">${fmtMoney(summary.year_net_cash)}</b></div>
      </div>
    </section>
    <header class="page-head"><div><h2>Outstanding credit by customer</h2><p class="muted">Current balances across open credit bills (all invoice dates).</p></div></header>
    <div class="list">${creditRows}</div>
    <header class="page-head"><div><h2>Expense register</h2><p class="muted">Most recent expenses</p></div></header>
    <div class="toolbar"><div class="search">${ic('search')}<input data-in="eq" value="${esc(S.q.expenses)}" placeholder="Search category, party, reference or note" aria-label="Search expenses"></div></div>
    <div class="list" id="expense-list">${expenseRows()}</div>`;
}
actions['prepare-wa-reminders'] = async () => {
  const customers = await api('/customers');
  const owing = customers.filter(customer => customer.due > 0);
  const reachable = owing.filter(customer => whatsappPhone(customer.phone));
  const totalDue = owing.reduce((total, customer) => total + customer.due, 0);
  const rows = reachable.map(customer => `<div class="row">
    <div class="r-main"><b>${esc(customer.name)}</b><span class="muted">${esc(customer.phone)}</span></div>
    <div class="num r-right"><b>${fmtMoney(customer.due)} due</b>${customer.interest_due > 0 ? `<span class="muted">${fmtMoney(customer.interest_due)} interest</span>` : ''}</div>
    <div class="r-act"><a class="btn ghost sm" href="${whatsappWebLink(customer.phone, customerReminder(customer))}" target="_blank" rel="noopener noreferrer">Open reminder draft</a></div></div>`).join('');
  const unavailable = owing.length - reachable.length;
  openModal('WhatsApp payment reminders', `<p class="muted">Outstanding total: <b class="num">${fmtMoney(totalDue)}</b> across ${owing.length} ${owing.length === 1 ? 'customer' : 'customers'}. Select a draft to open it in WhatsApp, review it, and send it yourself. Nothing is sent automatically.</p>
    ${rows ? `<div class="list">${rows}</div>` : '<div class="empty">No customers with a phone number and a pending balance are ready for a reminder.</div>'}
    ${unavailable ? `<p class="muted" style="margin-top:12px">${unavailable} ${unavailable === 1 ? 'customer has' : 'customers have'} a pending balance but no usable phone number; add a phone number in Customers to prepare a reminder.</p>` : ''}`);
};
function expenseRows() {
  const q = S.q.expenses.toLowerCase();
  const rows = (S.expenses || []).filter(expense => !q ||
    `${expense.category} ${expense.party} ${expense.reference} ${expense.notes}`.toLowerCase().includes(q));
  if (!rows.length) return `<div class="empty">${S.expenses && S.expenses.length ? 'No expenses match.' : 'No expenses recorded yet.'}</div>`;
  return rows.map(expense => `<div class="row expense-row">
    <div class="r-main"><b>${esc(expense.category)}</b><span class="muted">${esc(expense.party || 'No payee')}${expense.reference ? ' · ' + esc(expense.reference) : ''}</span></div>
    <span class="muted expense-date">${fmtDate(expense.date)}</span><span class="expense-method">${esc(expense.method)}</span>
    <b class="num expense-amount">${fmtMoney(expense.amount)}</b>
    <div class="r-act"><button class="btn ghost sm" data-act="edit-expense" data-id="${expense.id}">Edit</button></div>
    ${expense.notes ? `<span class="muted expense-note">${esc(expense.notes)}</span>` : ''}</div>`).join('');
}
inputs.eq = el => { S.q.expenses = el.value; const list = $('#expense-list'); if (list) list.innerHTML = expenseRows(); };
function expenseForm(expense) {
  const isNew = !expense;
  expense = expense || {amount: '', category: 'Rent', party: '', reference: '', method: 'Cash', notes: ''};
  const cats = ['Rent', 'Utilities', 'Salaries', 'Transport', 'Supplies', 'Marketing', 'Repairs', 'Taxes & fees', 'Other'];
  if (expense.category && !cats.includes(expense.category)) cats.unshift(expense.category);
  openModal(isNew ? 'Record expense' : 'Edit expense', `<form data-form="expense" class="stack">
    <input type="hidden" name="id" value="${expense.id || ''}">
    <div class="two">${field('Amount', 'amount', expense.amount, 'required inputmode="decimal" autofocus')}
      <label class="f"><span>Category</span><select name="category">${cats.map(c => `<option ${c === expense.category ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select></label></div>
    <div class="two">${field('Paid to', 'party', expense.party, 'maxlength="120"')}${field('Reference', 'reference', expense.reference, 'maxlength="60" placeholder="Receipt or transaction ID"')}</div>
    <label class="f"><span>Paid by</span><select name="method">${PAY_METHODS.map(method => `<option ${method === expense.method ? 'selected' : ''}>${method}</option>`).join('')}</select></label>
    ${field('Note', 'notes', expense.notes, 'maxlength="240"')}
    <div class="dlg-actions"><button class="btn">Save expense</button><button type="button" class="btn ghost" data-act="close">Cancel</button>
      ${isNew ? '' : `<button type="button" class="btn danger push" data-act="del-expense" data-id="${expense.id}">Delete</button>`}</div></form>`);
}
actions['new-expense'] = () => expenseForm();
actions['edit-expense'] = el => expenseForm((S.expenses || []).find(e => e.id === +el.dataset.id));
actions['del-expense'] = async el => {
  if (!confirm('Delete this expense?')) return;
  el.disabled = true;
  try {
    await api('/expenses/' + el.dataset.id, {method: 'DELETE'});
    closeModal(); toast('Expense deleted', 'ok');
    if (S.view === 'accounts') render();
  } finally { el.disabled = false; }
};
forms.expense = async f => {
  const d = Object.fromEntries(new FormData(f));
  const id = d.id; delete d.id;
  await api(id ? '/expenses/' + id : '/expenses', {method: id ? 'PUT' : 'POST', body: d});
  closeModal(); toast(id ? 'Expense updated' : 'Expense recorded', 'ok');
  if (S.view === 'accounts') render();
};
actions['dl-expenses'] = () => download('/export/expenses.csv' + financialYearQuery(), 'expenses.csv');

/* ---------- start ---------- */
async function startApp() {
  try {
    await loadAll();
    if (!location.hash) location.hash = '#/dashboard';
    render();
  } catch (err) {
    if ($('#login-screen').hidden) toast(err.message, 'err');
    else $('#login-error').textContent = err.message;
  }
}
(async function init() {
  try {
    const response = await fetch('/api/login');
    if (!response.ok) throw new Error('Could not check login settings.');
    const info = await response.json();
    accountConfigured = !!info.account_configured;
    recoveryKeyConfigured = !!info.recovery_key_configured;
    showLogin(accountConfigured, '', recoveryKeyConfigured);
  } catch (err) {
    showLogin(false, err.message || "Can't reach the server.", false);
  }
})();
})();
</script>
</body>
</html>
"""

MOBILE_PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#14303A"><title>StockBill mobile billing</title>
<style>
:root{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;color:#18343b;background:#f1f4f2;font-size:16px}
*{box-sizing:border-box}body{margin:0}button,input,select,textarea{font:inherit}button{min-height:44px;border:0;border-radius:9px;padding:10px 14px;background:#14303a;color:white;font-weight:700}
input,select,textarea{width:100%;min-height:44px;border:1px solid #d4dedb;border-radius:8px;padding:10px;background:#fff;color:inherit}
main{max-width:720px;margin:auto;padding:14px;padding-bottom:40px}.card{background:white;border:1px solid #dce4e1;border-radius:12px;padding:16px;margin-bottom:12px}
h1{font-size:21px;margin:0}h2{font-size:17px;margin:0 0 10px}.muted{color:#687b7f;font-size:14px}.stack{display:grid;gap:10px}
.head{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}.brand small{display:block;color:#687b7f;font-weight:500}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.product,.line{border:1px solid #e0e7e4;border-radius:9px;padding:11px;background:white;color:inherit;text-align:left}
.product{display:flex;flex-direction:column;gap:4px;min-height:92px}.product:disabled{opacity:.5}.product small,.line small{color:#687b7f}
.line{display:grid;grid-template-columns:1fr auto;gap:7px;margin-bottom:8px}.steps{display:flex;align-items:center;gap:6px}.steps button{min-width:42px;padding:6px}.steps input{width:64px;min-height:40px;padding:4px;text-align:center}
.chips{display:flex;gap:8px}.chips button{flex:1;background:#eef3f1;color:#18343b;border:1px solid #d4dedb}.chips button.on{background:#14303a;color:white}
.total{display:flex;justify-content:space-between;padding:10px 0;font-weight:800;font-size:18px;border-top:1px solid #e0e7e4}
.primary{width:100%;background:#f2a900;color:#18343b}.notice{padding:10px;background:#fff1d6;border-radius:8px}.error{color:#a52828}.qr{display:flex;align-items:center;gap:12px}.qr img{width:120px;height:120px}
[hidden]{display:none!important}
.scanner{width:100%;max-height:55vh;background:#102329;border-radius:9px}
</style></head>
<body><main>
  <section id="login" class="card stack">
    <div class="brand"><h1>StockBill</h1><small>Mobile billing</small></div>
    <p id="login-help" class="muted">Enter the mobile billing PIN.</p>
    <form id="login-form" class="stack"><input id="pin" type="password" inputmode="numeric" autocomplete="one-time-code" minlength="4" maxlength="12" placeholder="Mobile PIN" aria-label="Mobile PIN" required><button>Sign in</button></form>
    <p id="login-error" class="error" role="alert"></p>
    <p class="muted">The mobile PIN only grants access to billing. Use only on a trusted private Wi-Fi network. Camera scanning requires HTTPS, a supported browser, and a product QR/barcode containing its SKU.</p>
  </section>
  <section id="app" hidden>
    <header class="head"><div class="brand"><h1 id="shop-name">StockBill</h1><small>New transaction</small></div><button id="logout" type="button">Log out</button></header>
    <section class="card stack">
      <h2>Find items</h2>
      <input id="search" autocomplete="off" placeholder="Search item or enter SKU/barcode" aria-label="Search item or enter SKU/barcode">
      <p class="muted">A keyboard-style barcode reader can type into this field and press Enter.</p>
      <button id="scan-toggle" type="button">Scan barcode / QR code</button>
      <video id="scanner" class="scanner" playsinline hidden aria-label="Camera preview"></video>
      <p id="scan-help" class="muted" role="status"></p>
      <div id="products" class="grid"></div>
    </section>
    <section class="card stack">
      <h2>Current bill</h2>
      <label class="stack"><span>Customer (optional for walk-in sales)</span><select id="customer"></select></label>
      <div id="cart"></div>
      <div class="total"><span>Total</span><span id="total"></span></div>
      <div class="chips" role="group" aria-label="Payment method">
        <button type="button" data-pay="Cash">Cash</button>
        <button type="button" data-pay="UPI">UPI</button>
        <button type="button" data-pay="Credit">Credit</button>
      </div>
      <button id="part-toggle" class="chips" type="button">Record part payment</button>
      <label id="part-amount-wrap" class="stack" hidden><span>Amount received</span><input id="part-amount" type="number" min="0" step="0.01" inputmode="decimal"></label>
      <p id="credit-note" class="muted" hidden>The full bill amount will be added to this customer's pending balance.</p>
      <div id="qr-wrap" class="qr notice" hidden><img id="qr" alt="UPI payment QR"><span id="qr-label"></span></div>
      <label class="stack"><span>Note</span><input id="note" maxlength="200" placeholder="Optional"></label>
      <button id="save" class="primary" type="button">Confirm bill</button>
      <p id="status" role="status"></p>
    </section>
  </section>
</main>
<script>
(() => {
  const $ = selector => document.querySelector(selector);
  const state = {token:'',products:[],customers:[],settings:{},cart:[],customer:'',method:'Cash',part:false,qrUrl:'',qrRequest:0,scanStream:null,scanFrame:0,scanner:null,scanning:false};
  const esc = value => String(value ?? '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const roundQty = q => Math.round(Number(q || 0) * 1000) / 1000;
  const money = value => `${state.settings.currency || '₹'}${Number(value || 0).toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2})}`;
  async function request(path, options={}) {
    const headers = {};
    if (options.body !== undefined) headers['Content-Type'] = 'application/json';
    if (state.token) headers['X-Mobile-Token'] = state.token;
    const response = await fetch(`/api/mobile${path}`, {
      method: options.method || 'GET', headers,
      body: options.body === undefined ? undefined : JSON.stringify(options.body)
    });
    const contentType = response.headers.get('Content-Type') || '';
    if (!response.ok) {
      const detail = contentType.includes('application/json') ? await response.json() : {};
      if (response.status === 401 && state.token) logout(detail.error || 'Mobile session expired. Sign in again.', false);
      throw new Error(detail.error || 'Request failed.');
    }
    return contentType.includes('image/') ? response.blob() : response.json();
  }
  function message(text, error=false) { $('#status').textContent = text; $('#status').className = error ? 'error' : 'muted'; }
  function logout(text='', notify=true) {
    if (notify && state.token) {
      fetch('/api/mobile/logout', {method:'POST', headers:{'Content-Type':'application/json','X-Mobile-Token':state.token}, body:'{}'}).catch(() => {});
    }
    stopScanner();
    state.qrRequest += 1;
    if (state.qrUrl) URL.revokeObjectURL(state.qrUrl);
    state.qrUrl = ''; state.token = ''; $('#pin').value = '';
    $('#app').hidden = true; $('#login').hidden = false; $('#login-error').textContent = text;
  }
  function total() {
    const raw = state.cart.reduce((sum, item) => {
      const gross = Math.round(item.qty * item.price * 100) / 100;
      const taxable = gross;
      const tax = Math.round(taxable * item.tax_rate) / 100;
      return sum + taxable + tax;
    }, 0);
    const cents = Math.round(raw * 100) / 100;
    return state.settings.round_off ? Math.round(cents) : cents;
  }
  function paidNow() {
    if (state.method === 'Credit') return 0;
    if (state.part) return Math.round(Number($('#part-amount').value || 0) * 100) / 100;
    return total();
  }
  function renderProducts() {
    const query = $('#search').value.trim().toLowerCase();
    const rows = state.products.filter(item => !query || `${item.name} ${item.sku} ${item.category}`.toLowerCase().includes(query)).slice(0, 60);
    $('#products').innerHTML = rows.map(item => `<button type="button" class="product" data-item="${item.id}" ${!state.settings.allow_negative_stock && item.stock <= 0 ? 'disabled' : ''}>
      <b>${esc(item.name)}</b><small>${esc(item.sku)} · ${money(item.price)}</small><small>${Number(item.stock).toLocaleString()} ${esc(item.unit)} in stock</small></button>`).join('') || '<p class="muted">No matching items.</p>';
  }
  async function renderQr() {
    const wrap = $('#qr-wrap');
    const amount = state.part ? paidNow() : total();
    const requestId = ++state.qrRequest;
    if (state.method !== 'UPI' || !state.settings.upi_id || amount <= 0) {
      wrap.hidden = true;
      if (state.qrUrl) URL.revokeObjectURL(state.qrUrl);
      state.qrUrl = '';
      return;
    }
    try {
      const blob = await request(`/upi-qr?amount=${encodeURIComponent(amount.toFixed(2))}`);
      if (requestId !== state.qrRequest) return;
      if (state.qrUrl) URL.revokeObjectURL(state.qrUrl);
      state.qrUrl = URL.createObjectURL(blob); $('#qr').src = state.qrUrl;
      $('#qr-label').textContent = `Scan to pay ${money(amount)} to ${state.settings.upi_id}`;
      wrap.hidden = false;
    } catch (error) { message(error.message, true); }
  }
  function renderCart() {
    $('#cart').innerHTML = state.cart.length ? state.cart.map((item,index) => `<div class="line">
      <div><b>${esc(item.name)}</b><br><small>${money(item.price)} each</small></div>
      <div class="steps"><button type="button" data-qty="minus" data-index="${index}" aria-label="Decrease ${esc(item.name)}">−</button>
      <input type="number" step="any" min="0" inputmode="decimal" data-qty-input="${index}" value="${item.qty}" aria-label="Quantity for ${esc(item.name)}">
      <button type="button" data-qty="plus" data-index="${index}" aria-label="Increase ${esc(item.name)}">+</button></div>
      </div>`).join('') : '<p class="muted">Add an item to start a bill.</p>';
    $('#total').textContent = money(total());
    $('#part-toggle').hidden = state.method === 'Credit';
    $('#part-toggle').classList.toggle('on', state.part);
    $('#part-toggle').textContent = state.part ? 'Part payment on' : 'Record part payment';
    $('#part-amount-wrap').hidden = !state.part;
    $('#customer').required = false;
    $('#credit-note').hidden = state.method !== 'Credit' && !state.part;
    $('#credit-note').textContent = state.method === 'Credit'
      ? "The full bill amount will be added to this customer's pending balance."
      : 'The unpaid balance will be added to this customer.';
    $('#save').textContent = state.part && state.method !== 'Credit'
      ? `Confirm bill (${money(paidNow())} received)` : `Confirm bill for ${money(total())}`;
    document.querySelectorAll('[data-pay]').forEach(button => button.classList.toggle('on', button.dataset.pay === state.method));
    renderQr();
  }
  function addItem(item) {
    const line = state.cart.find(row => row.id === item.id);
    const inCart = line ? line.qty : 0;
    let add = 1;
    if (!state.settings.allow_negative_stock) {
      const left = roundQty(item.stock - inCart);
      if (left <= 0) return message(`Only ${roundQty(item.stock)} ${item.unit} of ${item.name} in stock.`, true);
      add = Math.min(1, left);
    }
    if (line) line.qty = roundQty(line.qty + add);
    else state.cart.push({id:item.id,product_id:item.id,name:item.name,sku:item.sku,unit:item.unit,qty:add,price:item.price,tax_rate:item.tax_rate,stock:item.stock});
    $('#search').value = ''; renderProducts(); renderCart(); message('');
    $('#search').focus();
  }
  function stopScanner() {
    state.scanning = false;
    if (state.scanFrame) cancelAnimationFrame(state.scanFrame);
    state.scanFrame = 0;
    if (state.scanStream) state.scanStream.getTracks().forEach(track => track.stop());
    state.scanStream = null;
    $('#scanner').srcObject = null;
    $('#scanner').hidden = true;
    $('#scan-toggle').textContent = 'Scan barcode / QR code';
  }
  async function scanFrame() {
    if (!state.scanning) return;
    const video = $('#scanner');
    if (video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
      try {
        const codes = await state.scanner.detect(video);
        const value = codes.find(code => code.rawValue)?.rawValue.trim();
        if (value) {
          const matches = state.products.filter(item => item.active && item.sku.trim().toLowerCase() === value.toLowerCase());
          if (matches.length === 1) {
            stopScanner();
            addItem(matches[0]);
            return;
          }
          $('#scan-help').textContent = matches.length
            ? 'This code matches multiple items; update the SKUs so each item is unique.'
            : `No item found for code "${value}". Item codes must contain the exact SKU.`;
          $('#scan-help').className = 'error';
        }
      } catch (error) {
        stopScanner();
        message(`Could not scan the camera image: ${error.message}`, true);
        return;
      }
    }
    if (state.scanning) state.scanFrame = requestAnimationFrame(scanFrame);
  }
  async function startScanner() {
    if (!window.isSecureContext) {
      $('#scan-help').textContent = 'Camera scanning needs HTTPS. Restart StockBill with --tls-cert and --tls-key, then open its HTTPS address on your phone.';
      $('#scan-help').className = 'error';
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia || !('BarcodeDetector' in window)) {
      $('#scan-help').textContent = 'This browser does not support camera barcode scanning. Use a supported browser or enter the SKU/barcode above.';
      $('#scan-help').className = 'error';
      return;
    }
    try {
      const supported = await BarcodeDetector.getSupportedFormats();
      const formats = ['qr_code','ean_13','ean_8','upc_a','upc_e','code_128','code_39','itf','codabar']
        .filter(format => supported.includes(format));
      if (!formats.length) throw new Error('No supported QR or barcode formats are available.');
      state.scanner = new BarcodeDetector({formats});
      state.scanStream = await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'}},audio:false});
      const video = $('#scanner');
      video.srcObject = state.scanStream;
      video.hidden = false;
      await video.play();
      state.scanning = true;
      $('#scan-help').textContent = 'Point the rear camera at an item QR code or barcode containing its SKU.';
      $('#scan-help').className = 'muted';
      $('#scan-toggle').textContent = 'Stop scanning';
      state.scanFrame = requestAnimationFrame(scanFrame);
    } catch (error) {
      stopScanner();
      $('#scan-help').textContent = error.name === 'NotAllowedError'
        ? 'Camera access was denied. Allow camera access in your browser settings and try again.'
        : `Could not start the camera scanner: ${error.message}`;
      $('#scan-help').className = 'error';
    }
  }
  async function load() {
    const [settings,products,customers] = await Promise.all([request('/settings'),request('/products'),request('/customers')]);
    state.settings = settings; state.products = products; state.customers = customers;
    $('#shop-name').textContent = settings.business_name || 'StockBill';
    $('#customer').innerHTML = '<option value="">Walk-in customer (no saved customer)</option>' + customers.map(customer =>
      `<option value="${customer.id}">${esc(customer.name)}${customer.phone ? ` (${esc(customer.phone)})` : ''}</option>`).join('');
    $('#customer').value = state.customer;
    $('#app').hidden = false; $('#login').hidden = true;
    renderProducts(); renderCart();
  }
  $('#login-form').addEventListener('submit', async event => {
    event.preventDefault();
    $('#login-error').textContent = '';
    try {
      const response = await fetch('/api/mobile/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pin:$('#pin').value})});
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.error || 'Sign-in failed.');
      state.token = data.mobile_token || ''; $('#pin').value = ''; await load();
    } catch (error) { state.token = ''; $('#login-error').textContent = error.message; }
  });
  $('#search').addEventListener('input', renderProducts);
  $('#scan-toggle').addEventListener('click', () => {
    if (state.scanning) stopScanner();
    else startScanner();
  });
  $('#search').addEventListener('keydown', event => {
    if (event.key !== 'Enter') return;
    event.preventDefault();
    const query = event.currentTarget.value.trim().toLowerCase();
    const matches = state.products.filter(item => item.active && item.sku.toLowerCase() === query);
    if (matches.length === 1) addItem(matches[0]);
    else message(matches.length ? 'Several items match; select the correct item.' : 'No exact SKU/barcode found.', true);
  });
  $('#products').addEventListener('click', event => {
    const button = event.target.closest('[data-item]');
    const item = state.products.find(row => row.id === Number(button && button.dataset.item));
    if (item) addItem(item);
  });
  $('#cart').addEventListener('click', event => {
    const button = event.target.closest('[data-qty]');
    if (!button) return;
    const index = Number(button.dataset.index);
    const item = state.cart[index];
    if (!item) return;
    if (button.dataset.qty === 'plus') {
      if (!state.settings.allow_negative_stock && item.qty >= item.stock) return message(`Only ${roundQty(item.stock)} ${item.unit} of ${item.name} in stock.`, true);
      item.qty = roundQty(item.qty + 1);
      if (!state.settings.allow_negative_stock && item.qty > item.stock) item.qty = roundQty(item.stock);
    } else {
      item.qty = roundQty(item.qty - 1);
      if (item.qty <= 0) state.cart.splice(index, 1);
    }
    renderCart();
  });
  $('#cart').addEventListener('change', event => {
    const input = event.target.closest('[data-qty-input]');
    if (!input) return;
    const index = Number(input.dataset.qtyInput);
    const item = state.cart[index];
    if (!item) return;
    const parsed = roundQty(input.value);
    if (!(parsed > 0)) {
      state.cart.splice(index, 1);
    } else if (!state.settings.allow_negative_stock && parsed > item.stock) {
      item.qty = roundQty(item.stock);
      message(`Only ${roundQty(item.stock)} ${item.unit} of ${item.name} in stock.`, true);
    } else {
      item.qty = parsed;
    }
    renderCart();
  });
  document.querySelectorAll('[data-pay]').forEach(button => button.addEventListener('click', () => {
    state.method = button.dataset.pay;
    if (state.method === 'Credit') state.part = false;
    renderCart();
  }));
  $('#part-toggle').addEventListener('click', () => {
    state.part = !state.part;
    if (state.part) $('#part-amount').value = total().toFixed(2);
    renderCart();
  });
  $('#part-amount').addEventListener('input', () => {
    $('#save').textContent = `Confirm bill (${money(paidNow())} received)`;
    renderQr();
  });
  $('#customer').addEventListener('change', event => { state.customer = event.target.value; });
  $('#logout').addEventListener('click', () => logout());
  $('#save').addEventListener('click', async event => {
    if (!state.cart.length) return message('Add at least one item.', true);
    const customer = state.customers.find(row => String(row.id) === String(state.customer));
    if (state.method === 'Credit' && !customer) {
      $('#customer').focus(); return message('Select a saved customer for a credit transaction.', true);
    }
    if (customer && !customer.phone) {
      $('#customer').focus(); return message('Add a phone number to the selected customer before billing.', true);
    }
    if (state.part && !(paidNow() > 0 && paidNow() <= total())) return message('Enter an amount above zero and no more than the bill total.', true);
    if ((state.method === 'Credit' || (state.part && paidNow() < total())) && !customer) {
      $('#customer').focus(); return message('Select a saved customer for an unpaid or part-paid transaction.', true);
    }
    const button = event.currentTarget; button.disabled = true;
    try {
      const invoice = await request('/invoices',{method:'POST',body:{
        customer_id:state.customer || null, paid:state.method === 'Credit' ? 0 : paidNow(),
        payment_method:state.method, notes:$('#note').value,
        items:state.cart.map(item => ({product_id:item.product_id,qty:item.qty}))
      }});
      state.cart = []; state.customer = ''; state.part = false; $('#part-amount').value = ''; $('#note').value = ''; $('#customer').value = '';
      await load(); message(`Saved ${invoice.number} for ${money(invoice.grand_total)}.`);
    } catch (error) { message(error.message, true); }
    finally { button.disabled = false; }
  });
  fetch('/api/mobile/login').then(response => response.json()).then(info => {
    if (!info.pin_enabled) {
      $('#login-help').textContent = 'Mobile billing is disabled. Set a separate mobile PIN in the main app Settings.';
      $('#login-form').hidden = true;
    } else $('#pin').focus();
  }).catch(() => { $('#login-error').textContent = "Can't reach StockBill. Check the server and Wi-Fi connection."; });
})();
</script></body></html>"""
