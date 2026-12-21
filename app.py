"""
AURA Research - luxury glass front end for the multi-agent research system.

Put this file next to pipeline.py / agents.py / tools.py and run:
    streamlit run app.py
Requires: streamlit >= 1.39   (pip install -U streamlit)

Pages: Welcome -> Dashboard | New Research | Meet the Agents | History
Your research history is saved next to this file in  aura_data.json
"""

import html
import json
import os
import random
import re
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE / ".env", override=True)
DATA_FILE = BASE / "aura_data.json"
OWNER_NAME = "Your Name"  # shown in the footer, change it to your name

st.set_page_config(page_title="Aura Research", page_icon="💎", layout="wide",
                   initial_sidebar_state="collapsed")

# =============================================================== CSS
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&family=Playfair+Display:wght@600;700;800&display=swap');

:root{
  --gold:#d9b46c; --gold-hi:#f3dfaa; --gold-lo:#a67c2e; --emerald:#0f6b57; --wine:#6b1f3a;
  --ink:#f6eedf; --muted:#b9ac92; --glass:rgba(255,248,235,.06); --glass2:rgba(255,248,235,.11);
  --border:rgba(231,200,130,.22); --mx:0; --my:0;
}
html, body, .stApp, [class*="css"]{font-family:'Outfit',sans-serif !important;}
.stApp{background:linear-gradient(125deg,#07070c,#0d0e18,#0a1012,#120a12,#07070c);background-size:400% 400%;
  animation:bgshift 30s ease infinite;color:var(--ink);}
@keyframes bgshift{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"]{visibility:hidden;height:0;}
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"]{display:none !important;}
.block-container{max-width:1180px;padding-top:1.4rem;padding-bottom:3rem;position:relative;z-index:2;}
h1,h2,h3,h4,p,label,li{color:var(--ink);}
::selection{background:rgba(217,180,108,.35);}
iframe{position:absolute;opacity:0;pointer-events:none;}
.stElementContainer:has(> iframe){position:absolute;height:0;overflow:hidden;margin:0;}

/* ---------- living background (sits BEHIND the content) ---------- */
.bg{position:fixed;inset:0;z-index:-1;pointer-events:none;overflow:hidden;}
.layer{position:absolute;inset:0;transition:transform .25s ease-out;}
.l1{transform:translate(calc(var(--mx)*-26px),calc(var(--my)*-26px));}
.l2{transform:translate(calc(var(--mx)*-52px),calc(var(--my)*-52px));}
.blob{position:absolute;border-radius:50%;filter:blur(90px);animation:float 24s ease-in-out infinite;}
.b1{width:560px;height:560px;background:#0f6b57;opacity:.45;top:-160px;left:-140px;}
.b2{width:500px;height:500px;background:#6b1f3a;opacity:.45;bottom:-170px;right:-120px;animation-duration:30s;animation-delay:-8s;}
.b3{width:380px;height:380px;background:#d9b46c;opacity:.16;top:38%;left:52%;animation-duration:34s;animation-delay:-14s;}
.b4{width:340px;height:340px;background:#1d3a6b;opacity:.35;top:58%;left:6%;animation-duration:27s;animation-delay:-4s;}
@keyframes float{0%,100%{transform:translate(0,0) scale(1)}33%{transform:translate(80px,-60px) scale(1.14)}66%{transform:translate(-60px,70px) scale(.9)}}
.orbit{position:absolute;left:50%;top:50%;border-radius:50%;border:1px solid rgba(217,180,108,.10);transform:translate(-50%,-50%) rotate(0deg);animation:orb 70s linear infinite;}
.orbit::after{content:"";position:absolute;top:-4px;left:50%;width:8px;height:8px;border-radius:50%;background:var(--gold);box-shadow:0 0 14px var(--gold);}
.o1{width:520px;height:520px;} .o2{width:820px;height:820px;animation-duration:110s;animation-direction:reverse;} .o3{width:1150px;height:1150px;animation-duration:160s;}
@keyframes orb{to{transform:translate(-50%,-50%) rotate(360deg)}}
.ficon{position:absolute;opacity:.17;filter:drop-shadow(0 0 10px rgba(217,180,108,.5));animation:drift ease-in-out infinite;}
@keyframes drift{0%,100%{transform:translate(0,0) rotate(-8deg)}25%{transform:translate(26px,-38px) rotate(6deg)}50%{transform:translate(-18px,-70px) rotate(-4deg)}75%{transform:translate(-34px,-26px) rotate(9deg)}}
.star{position:absolute;width:2px;height:2px;border-radius:50%;background:#fff3d2;animation:twinkle ease-in-out infinite;}
@keyframes twinkle{0%,100%{opacity:.08;transform:scale(.6)}50%{opacity:.9;transform:scale(1.7)}}
.bubble{position:absolute;bottom:-120px;border-radius:50%;border:1px solid rgba(243,223,170,.25);
  background:radial-gradient(circle at 30% 28%,rgba(255,240,200,.30),rgba(255,240,200,.02) 60%);animation:rise linear infinite;}
@keyframes rise{0%{transform:translate(0,0);opacity:0}10%{opacity:.9}50%{transform:translate(26px,-60vh)}90%{opacity:.6}100%{transform:translate(-20px,-120vh);opacity:0}}
.aura-ripple{position:absolute;border-radius:50%;background:rgba(255,235,190,.5);transform:scale(0);animation:ripple .65s ease-out;pointer-events:none;}
@keyframes ripple{to{transform:scale(4);opacity:0}}

/* ---------- 3D Earth logo ---------- */
.logo-wrap{position:relative;flex:none;animation:levitate 5s ease-in-out infinite;}
@keyframes levitate{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
.logo-scene{width:104px;height:104px;perspective:700px;position:absolute;left:0;top:0;transform-origin:top left;}
.atmo{position:absolute;left:2px;top:2px;width:100px;height:100px;border-radius:50%;z-index:0;
  background:radial-gradient(circle,rgba(0,0,0,0) 54%,rgba(130,200,255,.38) 64%,rgba(217,180,108,.16) 73%,rgba(0,0,0,0) 80%);
  animation:atmo 4s ease-in-out infinite;}
@keyframes atmo{0%,100%{opacity:.75;transform:scale(1)}50%{opacity:1;transform:scale(1.06)}}
.globe{position:absolute;left:10px;top:10px;width:84px;height:84px;border-radius:50%;z-index:1;overflow:hidden;
  background-color:#0d4a8a;background-image:url("__EARTH__");background-size:168px 84px;background-repeat:repeat-x;background-position:0 0;
  animation:spinEarth 22s linear infinite;
  box-shadow:inset -16px -10px 26px rgba(0,0,0,.78),inset 6px 6px 14px rgba(255,240,200,.35),0 0 24px rgba(217,180,108,.5),0 0 54px rgba(60,140,220,.3);}
.globe::before{content:"";position:absolute;inset:0;border-radius:50%;
  background-image:url("__CLOUDS__");background-size:168px 84px;background-repeat:repeat-x;background-position:0 0;
  animation:spinEarth 14s linear infinite;opacity:.8;}
.globe::after{content:"";position:absolute;inset:0;border-radius:50%;
  background:radial-gradient(circle at 30% 26%,rgba(255,255,255,.42),rgba(255,255,255,0) 40%),radial-gradient(circle at 72% 78%,rgba(0,0,0,0) 40%,rgba(0,0,0,.5) 100%);}
@keyframes spinEarth{from{background-position:0 0}to{background-position:-168px 0}}
.hoop{position:absolute;left:-10px;top:-10px;width:124px;height:124px;border-radius:50%;border:2px solid rgba(243,223,170,.9);
  box-shadow:0 0 12px rgba(217,180,108,.65);animation:hoopglow 4s ease-in-out infinite;}
.hoop.h1{transform:rotateZ(-22deg) rotateX(76deg);}
.hoop.h2{left:-4px;top:-4px;width:112px;height:112px;border:1.5px solid rgba(60,200,170,.75);box-shadow:0 0 12px rgba(15,170,140,.55);
  transform:rotateZ(30deg) rotateX(76deg);animation-delay:-2s;}
.hoop.back{clip-path:inset(0 0 50% 0);z-index:0;}
.hoop.front{clip-path:inset(50% 0 0 0);z-index:2;}
@keyframes hoopglow{0%,100%{opacity:.7}50%{opacity:1}}
.logo-shadow{position:absolute;bottom:-8px;left:18%;width:64%;height:10px;border-radius:50%;
  background:radial-gradient(rgba(217,180,108,.5),transparent 70%);animation:shadow 5s ease-in-out infinite;}
@keyframes shadow{0%,100%{transform:scale(1);opacity:.9}50%{transform:scale(.7);opacity:.5}}

/* ---------- typography ---------- */
.brand{font:800 3rem/1.05 'Playfair Display',serif;letter-spacing:-.01em;margin:0;
  background:linear-gradient(90deg,#f6eedf,#f3dfaa,#d9b46c,#f6eedf);background-size:250% 100%;
  -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;animation:shine 8s linear infinite;}
.brand.xl{font-size:4.2rem;}
@keyframes shine{to{background-position:250% 0}}
.hello{letter-spacing:.32em;text-transform:uppercase;font-size:.8rem;color:var(--gold);margin-bottom:10px;}
.sub{color:var(--muted);font-size:1.1rem;font-weight:300;line-height:1.6;}
.gold-line{height:1px;margin:14px 0 6px 0;background:linear-gradient(90deg,transparent,var(--gold),transparent);background-size:200% 100%;animation:sweep 6s linear infinite;}
@keyframes sweep{to{background-position:200% 0}}
.pill{display:inline-flex;align-items:center;gap:8px;padding:6px 15px;border-radius:999px;font-size:.82rem;margin:3px 6px 3px 0;
  background:var(--glass);border:1px solid var(--border);backdrop-filter:blur(10px);color:var(--muted);}
.dot{width:8px;height:8px;border-radius:50%;background:#34d399;animation:pulse 2s infinite;}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(52,211,153,.7)}70%{box-shadow:0 0 0 10px rgba(52,211,153,0)}100%{box-shadow:0 0 0 0 rgba(52,211,153,0)}}

/* ---------- glass surfaces ---------- */
.glass,[class*="st-key-card"]{
  background:var(--glass);border:1px solid var(--border);border-radius:26px;
  backdrop-filter:blur(24px) saturate(140%);-webkit-backdrop-filter:blur(24px) saturate(140%);
  box-shadow:0 12px 44px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,240,200,.16);
  transition:transform .35s ease, box-shadow .35s ease, border-color .35s ease;}
[class*="st-key-card"]{padding:24px 28px;margin:16px 0;}
[class*="st-key-card"]:hover{transform:translateY(-4px);border-color:rgba(243,223,170,.5);
  box-shadow:0 20px 56px rgba(0,0,0,.5),0 0 34px rgba(217,180,108,.14), inset 0 1px 0 rgba(255,240,200,.22);}
.tilt{transition:transform .18s ease-out, box-shadow .3s ease, border-color .3s ease;will-change:transform;}
.tilt:hover{border-color:rgba(243,223,170,.55) !important;box-shadow:0 22px 50px rgba(0,0,0,.5),0 0 30px rgba(217,180,108,.18);}

/* ---------- navbar ---------- */
.st-key-navbar{padding:10px 18px;margin:0 0 6px 0;border-radius:22px;background:var(--glass);border:1px solid var(--border);
  backdrop-filter:blur(24px);box-shadow:0 10px 36px rgba(0,0,0,.4);}
.nav-brand{display:flex;align-items:center;gap:12px;font:700 1.3rem 'Playfair Display',serif;
  background:linear-gradient(90deg,#f3dfaa,#d9b46c);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;}
.nav-brand .logo-wrap{animation:none;}

/* ---------- inputs ---------- */
[data-testid="stForm"]{border:none !important;padding:0 !important;background:transparent !important;}
.stTextInput input{background:rgba(255,248,235,.07) !important;color:var(--ink) !important;border:1px solid var(--border) !important;
  border-radius:16px !important;padding:15px 18px !important;font-size:1.05rem !important;transition:all .3s ease;}
.stTextInput input::placeholder{color:#857a64 !important;}
.stTextInput input:hover{border-color:rgba(243,223,170,.55) !important;}
.stTextInput input:focus{border-color:var(--gold) !important;box-shadow:0 0 0 4px rgba(217,180,108,.18),0 0 26px rgba(217,180,108,.28) !important;background:rgba(255,248,235,.11) !important;}
.stTextInput label{color:var(--muted) !important;}

/* ---------- living buttons ---------- */
.stButton>button,.stDownloadButton>button,[data-testid="stFormSubmitButton"] button{
  position:relative;overflow:hidden;border-radius:999px !important;padding:.62rem 1.3rem !important;
  background:var(--glass2) !important;color:var(--ink) !important;border:1px solid var(--border) !important;
  backdrop-filter:blur(12px);font-weight:500 !important;font-size:.95rem !important;
  transition:transform .3s cubic-bezier(.2,.9,.3,1.4), box-shadow .3s ease, background .3s ease, border-color .3s ease !important;}
.stButton>button::before,.stDownloadButton>button::before,[data-testid="stFormSubmitButton"] button::before{
  content:"";position:absolute;top:0;left:-120%;width:60%;height:100%;
  background:linear-gradient(100deg,transparent,rgba(255,240,200,.4),transparent);transform:skewX(-20deg);transition:left .6s ease;}
.stButton>button:hover::before,.stDownloadButton>button:hover::before,[data-testid="stFormSubmitButton"] button:hover::before{left:140%;}
.stButton>button:hover,.stDownloadButton>button:hover,[data-testid="stFormSubmitButton"] button:hover{
  transform:translateY(-4px) scale(1.04);border-color:rgba(243,223,170,.8) !important;
  box-shadow:0 14px 30px rgba(0,0,0,.45),0 0 24px rgba(217,180,108,.4);background:rgba(255,240,200,.16) !important;}
.stButton>button:active,.stDownloadButton>button:active,[data-testid="stFormSubmitButton"] button:active{transform:translateY(0) scale(.96);}
.stButton>button p,.stDownloadButton>button p,[data-testid="stFormSubmitButton"] button p{color:inherit !important;}
[data-testid="stFormSubmitButton"] button{background:linear-gradient(135deg,#f3dfaa,#d9b46c 45%,#a67c2e) !important;
  color:#1b1407 !important;border:none !important;font-weight:600 !important;box-shadow:0 10px 28px rgba(217,180,108,.35);}
[data-testid="stFormSubmitButton"] button:hover{box-shadow:0 16px 38px rgba(217,180,108,.55),0 0 30px rgba(243,223,170,.5);background:linear-gradient(135deg,#fff0c4,#e7c982 45%,#b88a3c) !important;}

/* ---------- stepper ---------- */
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:8px 0;}
.step{position:relative;padding:20px 14px;border-radius:22px;text-align:center;background:var(--glass);border:1px solid var(--border);
  backdrop-filter:blur(16px);opacity:.5;transition:all .4s ease;}
.step .ico{font-size:1.9rem;margin-bottom:4px;} .step .t{font-weight:600;} .step .d{font-size:.8rem;color:var(--muted);}
.step.active{opacity:1;border-color:var(--gold);box-shadow:0 0 30px rgba(217,180,108,.4);animation:glow 1.6s ease-in-out infinite;}
.step.active .ico{animation:bob 1.2s ease-in-out infinite;}
.step.done{opacity:1;border-color:rgba(52,211,153,.55);}
.step.done::after{content:"✓";position:absolute;top:8px;right:14px;color:#34d399;font-weight:700;}
@keyframes glow{50%{box-shadow:0 0 46px rgba(217,180,108,.7)}}
@keyframes bob{50%{transform:translateY(-6px) scale(1.14)}}

/* ---------- welcome / banner ---------- */
.welcome{text-align:center;padding:34px 10px 6px 10px;}
.welcome .logo-wrap{margin:0 auto 34px auto;}
.banner{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:30px 36px;border-radius:30px;margin:12px 0;
  background:linear-gradient(120deg,rgba(217,180,108,.14),rgba(255,248,235,.05) 50%,rgba(15,107,87,.16));border:1px solid var(--border);
  backdrop-filter:blur(24px);box-shadow:0 14px 48px rgba(0,0,0,.4);}
.banner h2{font:700 2.1rem 'Playfair Display',serif;margin:4px 0 8px 0;color:var(--ink);}
.strip{padding:22px 28px;border-radius:24px;margin:10px 0;background:linear-gradient(120deg,rgba(217,180,108,.12),rgba(255,248,235,.04));border:1px solid var(--border);}
.strip .t{font:700 1.7rem 'Playfair Display',serif;} 

/* ---------- stats / chart / lists ---------- */
.stat-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:10px 0;}
.stat-card{padding:22px 18px;border-radius:22px;background:var(--glass);border:1px solid var(--border);backdrop-filter:blur(18px);text-align:center;}
.stat-card .num{font:800 2.3rem 'Playfair Display',serif;background:linear-gradient(135deg,#f3dfaa,#d9b46c);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;}
.stat-card .lbl{color:var(--muted);font-size:.85rem;letter-spacing:.06em;text-transform:uppercase;}
.chart{display:flex;align-items:flex-end;gap:12px;height:170px;padding-top:10px;}
.bar-col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;}
.bar{width:100%;max-width:46px;height:var(--h);border-radius:12px 12px 4px 4px;background:linear-gradient(180deg,#f3dfaa,#a67c2e);
  box-shadow:0 0 18px rgba(217,180,108,.35);transform-origin:bottom;animation:grow .9s cubic-bezier(.2,.9,.3,1) both;}
@keyframes grow{from{transform:scaleY(0)}}
.bar-n{font-size:.8rem;color:var(--gold-hi);margin-bottom:4px;} .bar-l{font-size:.78rem;color:var(--muted);margin-top:6px;}
.row{padding:14px 18px;border-radius:18px;margin:6px 0;background:var(--glass);border:1px solid var(--border);transition:all .3s ease;}
.row:hover{transform:translateX(6px);border-color:rgba(243,223,170,.55);}
.row .rt{font-weight:600;} .row .rm{color:var(--muted);font-size:.84rem;}
.h3g{font:700 1.4rem 'Playfair Display',serif;margin:0 0 10px 0;color:var(--gold-hi);}
.muted{color:var(--muted);}

/* ---------- agents page ---------- */
.flow{display:flex;align-items:center;justify-content:center;gap:0;flex-wrap:wrap;margin:6px 0 2px 0;}
.node{width:62px;height:62px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:1.7rem;
  background:var(--glass2);border:1px solid var(--border);transition:all .4s ease;}
.node.on{border-color:var(--gold);box-shadow:0 0 30px rgba(217,180,108,.6);transform:scale(1.18);}
.link{width:70px;height:2px;background:repeating-linear-gradient(90deg,var(--gold) 0 8px,transparent 8px 16px);background-size:32px 2px;animation:dash 1s linear infinite;opacity:.7;}
@keyframes dash{to{background-position:32px 0}}
.a-head{display:flex;align-items:center;gap:22px;margin-bottom:6px;}
.a-icon{font-size:3.4rem;animation:levitate 3.5s ease-in-out infinite;filter:drop-shadow(0 0 18px rgba(217,180,108,.6));}
.a-name{font:700 2rem 'Playfair Display',serif;color:var(--gold-hi);}
.chip{display:inline-block;padding:6px 14px;border-radius:12px;margin:4px 8px 4px 0;font-size:.85rem;background:var(--glass);border:1px solid var(--border);color:var(--muted);}
.chip b{color:var(--ink);}
.tl-step{display:flex;gap:16px;padding:12px 0;opacity:0;animation:fadeup .7s ease forwards;animation-delay:calc(var(--i)*.14s);position:relative;}
.tl-step:not(:last-child)::before{content:"";position:absolute;left:19px;top:52px;bottom:-10px;width:2px;background:linear-gradient(var(--gold),transparent);opacity:.5;}
@keyframes fadeup{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.tl-num{flex:none;width:40px;height:40px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;color:#1b1407;
  background:linear-gradient(135deg,#f3dfaa,#d9b46c);box-shadow:0 0 18px rgba(217,180,108,.5);}
.tl-t{font-weight:600;font-size:1.05rem;} .tl-d{color:var(--muted);font-size:.93rem;margin-top:2px;}

/* ---------- insights ---------- */
.pc{display:flex;gap:12px;padding:13px 16px;border-radius:16px;margin:8px 0;background:var(--glass);border:1px solid var(--border);transition:all .3s ease;
  animation:fadeup .6s ease both;}
.pc:hover{transform:translateX(5px);}
.pc.pro{border-left:3px solid #34d399;} .pc.con{border-left:3px solid #f59e0b;} .pc.key{border-left:3px solid var(--gold);}
.pc .mk{font-weight:700;} .pro .mk{color:#34d399;} .con .mk{color:#f59e0b;} .key .mk{color:var(--gold);}
.col-t{font:700 1.2rem 'Playfair Display',serif;margin:6px 0;}

/* ---------- tabs ---------- */
.stats-line{display:flex;gap:12px;flex-wrap:wrap;margin:2px 0 12px 0;}
.stat{padding:8px 16px;border-radius:14px;background:var(--glass);border:1px solid var(--border);font-size:.88rem;color:var(--muted);transition:all .3s ease;}
.stat:hover{transform:translateY(-3px);border-color:rgba(243,223,170,.55);} .stat b{color:var(--ink);font-size:1.05rem;margin-right:5px;}
.stTabs [data-baseweb="tab-list"]{gap:8px;background:transparent;flex-wrap:wrap;}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none !important;}
.stTabs button[data-baseweb="tab"]{border-radius:999px;padding:8px 18px;background:var(--glass);border:1px solid var(--border);transition:all .3s ease;}
.stTabs button[data-baseweb="tab"]:hover{transform:translateY(-3px);border-color:rgba(243,223,170,.6);}
.stTabs button[aria-selected="true"]{background:linear-gradient(135deg,#f3dfaa,#b88a3c);border-color:transparent;box-shadow:0 8px 24px rgba(217,180,108,.4);}
.stTabs button[aria-selected="true"] p{color:#1b1407 !important;font-weight:600;}
.stMarkdown a{color:var(--gold-hi) !important;}
.stMarkdown code{background:rgba(255,240,200,.1) !important;color:#f3dfaa !important;border-radius:6px;}
.foot{text-align:center;color:var(--muted);font-size:.82rem;margin-top:30px;letter-spacing:.08em;}

@media (max-width:820px){.steps,.stat-grid{grid-template-columns:repeat(2,1fr);}.brand.xl{font-size:2.6rem;}.banner{flex-direction:column;text-align:center;}}
@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important;}}
</style>
"""

# stylised Earth + cloud textures (inline SVG, no external files). Each one tiles seamlessly sideways.
_EARTH_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100" preserveAspectRatio="none">'
    '<defs><linearGradient id="o" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a74b8"/>'
    '<stop offset=".5" stop-color="#0d4a8a"/><stop offset="1" stop-color="#0a2f63"/></linearGradient>'
    '<linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6cbf74"/>'
    '<stop offset="1" stop-color="#2f7a4c"/></linearGradient></defs>'
    '<rect width="200" height="100" fill="url(#o)"/>'
    '<g fill="url(#l)" stroke="#e8d79c" stroke-width=".6" stroke-opacity=".55" stroke-linejoin="round">'
    '<path d="M10 14 L30 10 L52 14 L66 20 L62 28 L54 34 L46 40 L40 42 L36 36 L28 30 L18 24 Z"/>'
    '<path d="M62 6 L74 6 L72 14 L64 14 Z"/>'
    '<path d="M56 46 L66 44 L78 52 L76 62 L68 72 L62 82 L60 70 L58 58 Z"/>'
    '<path d="M92 38 L104 32 L118 34 L128 48 L120 56 L112 70 L104 68 L100 56 L92 50 Z"/>'
    '<path d="M96 24 L104 14 L118 12 L122 22 L112 30 L100 30 Z"/>'
    '<path d="M122 22 L130 10 L160 8 L182 16 L176 30 L166 38 L156 44 L146 38 L136 34 L130 40 L124 32 Z"/>'
    '<path d="M164 58 L178 54 L186 62 L180 72 L168 72 Z"/>'
    '</g>'
    '<rect width="200" height="6" fill="#eef6ff" opacity=".9"/>'
    '<rect y="93" width="200" height="7" fill="#eef6ff" opacity=".95"/>'
    '</svg>'
)
_CLOUD_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100" preserveAspectRatio="none">'
    '<g fill="#ffffff" opacity=".55">'
    '<ellipse cx="24" cy="30" rx="14" ry="3"/><ellipse cx="58" cy="60" rx="18" ry="3.5"/>'
    '<ellipse cx="96" cy="22" rx="12" ry="2.6"/><ellipse cx="120" cy="52" rx="16" ry="3"/>'
    '<ellipse cx="152" cy="34" rx="15" ry="3.2"/><ellipse cx="174" cy="70" rx="14" ry="3"/>'
    '<ellipse cx="80" cy="80" rx="13" ry="2.8"/><ellipse cx="40" cy="12" rx="10" ry="2.2"/>'
    '</g></svg>'
)
CSS = (CSS.replace("__EARTH__", "data:image/svg+xml," + quote(_EARTH_SVG, safe=""))
          .replace("__CLOUDS__", "data:image/svg+xml," + quote(_CLOUD_SVG, safe="")))
st.markdown(CSS, unsafe_allow_html=True)


def flat(s: str) -> str:
    """Collapse HTML to one line so Markdown never treats it as a code block."""
    return "".join(line.strip() for line in s.splitlines())


def esc(s) -> str:
    return html.escape(str(s))


# =============================================================== background + effects
_rnd = random.Random(21)
_icons = ["🔍", "📖", "✍️", "🧠", "⚡", "📊", "🌐", "💎", "✦", "📡", "🧭", "🔬"]
_ficons = "".join(
    f'<span class="ficon" style="left:{_rnd.randint(3, 94)}%;top:{_rnd.randint(6, 88)}%;font-size:{_rnd.randint(26, 54)}px;'
    f'animation-duration:{_rnd.randint(16, 34)}s;animation-delay:-{_rnd.randint(0, 30)}s">{ic}</span>'
    for ic in _icons + _icons[:5]
)
_stars = "".join(
    f'<span class="star" style="left:{_rnd.randint(0, 99)}%;top:{_rnd.randint(0, 99)}%;'
    f'animation-duration:{_rnd.randint(3, 8)}s;animation-delay:-{_rnd.randint(0, 8)}s"></span>'
    for _ in range(46)
)
_bubbles = ""
for _ in range(14):
    _s = _rnd.randint(14, 66)
    _bubbles += (f'<span class="bubble" style="left:{_rnd.randint(2, 96)}%;width:{_s}px;height:{_s}px;'
                 f'animation-duration:{_rnd.randint(18, 36)}s;animation-delay:-{_rnd.randint(0, 36)}s"></span>')

st.markdown(
    flat(
        f'<div class="bg"><div class="layer l1"><div class="blob b1"></div><div class="blob b2"></div>'
        f'<div class="blob b3"></div><div class="blob b4"></div>'
        f'<div class="orbit o1"></div><div class="orbit o2"></div><div class="orbit o3"></div></div>'
        f'<div class="layer l2">{_ficons}{_stars}{_bubbles}</div></div>'
    ),
    unsafe_allow_html=True,
)

# mouse effects: glow that follows the cursor, background parallax, 3D card tilt, click ripples
_FX_HTML = (
    """
<script>
(function () {
  var P = window.parent;
  if (P.__auraFX) return;
  var code = `
(function(){
  if (window.__auraFX) return; window.__auraFX = true;
  var root = document.documentElement;
  var g = document.createElement('div');
  g.style.cssText = 'position:fixed;width:420px;height:420px;border-radius:50%;pointer-events:none;z-index:1;mix-blend-mode:screen;' +
    'background:radial-gradient(circle,rgba(217,180,108,.16),transparent 65%);transform:translate(-50%,-50%);left:-999px;top:-999px;' +
    'transition:left .18s ease-out,top .18s ease-out;';
  document.body.appendChild(g);
  var cur = null;
  document.addEventListener('mousemove', function(e){
    g.style.left = e.clientX + 'px'; g.style.top = e.clientY + 'px';
    root.style.setProperty('--mx', (e.clientX / window.innerWidth - 0.5).toFixed(3));
    root.style.setProperty('--my', (e.clientY / window.innerHeight - 0.5).toFixed(3));
    var el = e.target && e.target.closest ? e.target.closest('.tilt') : null;
    if (cur && cur !== el) { cur.style.transform = ''; cur = null; }
    if (el) {
      var r = el.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
      el.style.transform = 'perspective(900px) rotateX(' + (-y * 9).toFixed(2) + 'deg) rotateY(' + (x * 11).toFixed(2) + 'deg) translateY(-5px)';
      cur = el;
    }
  });
  document.addEventListener('click', function(e){
    var b = e.target && e.target.closest ? e.target.closest('button') : null;
    if (!b) return;
    var r = b.getBoundingClientRect(), s = document.createElement('span');
    var d = Math.max(r.width, r.height);
    s.className = 'aura-ripple';
    s.style.cssText = 'width:' + d + 'px;height:' + d + 'px;left:' + (e.clientX - r.left - d / 2) + 'px;top:' + (e.clientY - r.top - d / 2) + 'px;';
    b.appendChild(s); setTimeout(function(){ s.remove(); }, 700);
  }, true);
})();`;
  var s = P.document.createElement('script');
  s.textContent = code;
  P.document.head.appendChild(s);
})();
</script>
"""
)
try:
    st.iframe(_FX_HTML, height=1)  # newer Streamlit
except Exception:  # noqa: BLE001  (older Streamlit)
    components.html(_FX_HTML, height=0)

# =============================================================== persistence
def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def load_data() -> dict:
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {"name": "", "last_visit": None, "history": []}


def save_data():
    data = {
        "name": st.session_state.name,
        "last_visit": st.session_state.visit_now,
        "history": st.session_state.history[-60:],
    }
    try:
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass


if "boot" not in st.session_state:
    _d = load_data()
    st.session_state.boot = True
    st.session_state.name = _d.get("name", "")
    st.session_state.history = _d.get("history", [])
    st.session_state.prev_visit = _d.get("last_visit")
    st.session_state.visit_now = now_iso()
    st.session_state.page = "welcome"
    st.session_state.current_id = None
    st.session_state.agent = "search"
    st.session_state.topic_input = ""
    st.session_state.autorun = False
    save_data()


# =============================================================== small helpers
def display_name() -> str:
    return st.session_state.name.strip() or "Sir"


def greeting() -> str:
    h = datetime.now().hour
    return "Good morning" if h < 12 else ("Good afternoon" if h < 17 else "Good evening")


def ago(iso) -> str:
    try:
        dt = datetime.fromisoformat(iso)
    except Exception:  # noqa: BLE001
        return "never"
    s = int((datetime.now() - dt).total_seconds())
    if s < 60:
        return "just now"
    if s < 3600:
        return f"{s // 60} min ago"
    if s < 86400:
        return f"{s // 3600} h ago"
    if s < 86400 * 30:
        return f"{s // 86400} d ago"
    return dt.strftime("%d %b %Y")


def fmt_dt(iso) -> str:
    try:
        return datetime.fromisoformat(iso).strftime("%d %b %Y, %H:%M")
    except Exception:  # noqa: BLE001
        return str(iso)


def snippet(text: str, n: int = 230) -> str:
    t = re.sub(r"[#*_`>|\-]+", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:n] + ("…" if len(t) > n else "")


def get_entry(eid):
    for e in st.session_state.history:
        if e.get("id") == eid:
            return e
    return None


def logo(scale: float = 1.0) -> str:
    """Spinning 3D Earth globe with an atmosphere glow and two tilted orbit hoops."""
    size = int(104 * scale)
    return flat(
        f'<div class="logo-wrap" style="width:{size}px;height:{size}px"><div class="logo-scene" style="transform:scale({scale})">'
        '<div class="atmo"></div>'
        '<div class="hoop h1 back"></div><div class="hoop h2 back"></div>'
        '<div class="globe"></div>'
        '<div class="hoop h1 front"></div><div class="hoop h2 front"></div>'
        '</div><div class="logo-shadow"></div></div>'
    )


# =============================================================== callbacks
def go(page: str):
    st.session_state.page = page


def open_entry(eid: str):
    st.session_state.current_id = eid
    st.session_state.page = "research"


def pick_topic(text: str):
    st.session_state.topic_input = text
    st.session_state.autorun = True
    st.session_state.page = "research"


def select_agent(aid: str):
    st.session_state.agent = aid


def delete_entry(eid: str):
    st.session_state.history = [e for e in st.session_state.history if e.get("id") != eid]
    if st.session_state.current_id == eid:
        st.session_state.current_id = None
    save_data()


def clear_history():
    st.session_state.history = []
    st.session_state.current_id = None
    save_data()


def new_search():
    st.session_state.current_id = None
    st.session_state.topic_input = ""


# =============================================================== agents + pipeline
try:
    import agents as agents_mod
    from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain
except Exception as exc:  # noqa: BLE001
    agents_mod = None
    _import_error = exc
else:
    _import_error = None


def to_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and "text" in block:
                parts.append(block["text"])
        return "\n".join(parts)
    return str(content)


def last_message(result: dict, name: str) -> str:
    if not result.get("messages"):
        raise RuntimeError(f"{name} returned no messages.")
    return to_text(result["messages"][-1].content)


STEPS = [
    ("🔍", "Search", "Finding fresh sources"),
    ("📖", "Read", "Scraping the best page"),
    ("✍️", "Write", "Drafting the report"),
    ("🧐", "Critique", "Reviewing quality"),
]


def render_steps(slot, current: int, all_done: bool = False):
    cards = ""
    for i, (icon, title, desc) in enumerate(STEPS):
        cls = "done" if (all_done or i < current) else ("active" if i == current else "")
        cards += f'<div class="step tilt {cls}"><div class="ico">{icon}</div><div class="t">{title}</div><div class="d">{desc}</div></div>'
    slot.markdown(flat(f'<div class="steps">{cards}</div>'), unsafe_allow_html=True)


def run_pipeline(topic: str, slot) -> dict:
    """Same four steps as pipeline.py, with the animated stepper updating live."""
    state: dict = {}
    render_steps(slot, 0)
    res = build_search_agent().invoke(
        {"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]}
    )
    state["search_results"] = last_message(res, "Search agent")

    render_steps(slot, 1)
    res = build_reader_agent().invoke(
        {"messages": [("user",
                       f"Based on the following search results about '{topic}', "
                       f"pick the most relevant URL and scrape it for deeper content.\n\n"
                       f"Search Results:\n{state['search_results'][:800]}")]}
    )
    state["scraped_content"] = last_message(res, "Reader agent")

    render_steps(slot, 2)
    combined = (f"SEARCH RESULTS:\n{state['search_results']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}")
    rep = writer_chain.invoke({"topic": topic, "research": combined})
    state["report"] = to_text(getattr(rep, "content", rep))

    render_steps(slot, 3)
    fb = critic_chain.invoke({"report": state["report"]})
    state["feedback"] = to_text(getattr(fb, "content", fb))

    render_steps(slot, 4, all_done=True)
    return state


def get_llm():
    """Use the model already defined in agents.py if there is one, else build a Gemini model."""
    for name in ("llm", "model", "chat_model", "gemini", "llm_model"):
        obj = getattr(agents_mod, name, None)
        if obj is not None and hasattr(obj, "invoke"):
            return obj
    from langchain_google_genai import ChatGoogleGenerativeAI
    return ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))


def make_insights(topic: str, report: str):
    """Pros, cons, key takeaways and follow-up topics. Returns None if anything fails."""
    try:
        prompt = (
            "You are a sharp analyst. Using ONLY the research report below about '" + topic + "', reply with "
            "valid JSON and nothing else (no markdown fences) in exactly this shape: "
            '{"pros": [3-5 strings], "cons": [3-5 strings], "takeaways": [3-4 strings], "next_topics": [4 strings]}. '
            "'pros' are the advantages or opportunities of the subject, 'cons' are its drawbacks, risks or limits, "
            "'takeaways' are the key points to remember, 'next_topics' are 4 short follow-up research topics worth exploring. "
            "Keep every string under 22 words.\n\nREPORT:\n" + report[:7000]
        )
        resp = get_llm().invoke(prompt)
        text = to_text(getattr(resp, "content", resp)).strip()
        text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
        m = re.search(r"\{.*\}", text, re.S)
        data = json.loads(m.group(0))
        out = {}
        for k in ("pros", "cons", "takeaways", "next_topics"):
            out[k] = [str(x) for x in data.get(k, []) if str(x).strip()][:5]
        return out if any(out.values()) else None
    except Exception:  # noqa: BLE001
        return None


# =============================================================== shared UI
def navbar():
    with st.container(key="navbar"):
        c = st.columns([2.6, 1.1, 1.1, 1.1, 1.1, 0.9], vertical_alignment="center")
        c[0].markdown(flat(f'<div class="nav-brand">{logo(0.42)}<span>Aura Research</span></div>'), unsafe_allow_html=True)
        c[1].button("🏛 Dashboard", key="nav_dashboard", on_click=go, args=("dashboard",), use_container_width=True)
        c[2].button("🔎 Research", key="nav_research", on_click=go, args=("research",), use_container_width=True)
        c[3].button("🧠 Agents", key="nav_agents", on_click=go, args=("agents",), use_container_width=True)
        c[4].button("🕘 History", key="nav_history", on_click=go, args=("history",), use_container_width=True)
        c[5].button("⌂ Home", key="nav_welcome", on_click=go, args=("welcome",), use_container_width=True)
    active = st.session_state.page
    if active in ("dashboard", "research", "agents", "history"):
        st.markdown(
            f"<style>.st-key-nav_{active} button{{background:linear-gradient(135deg,#f3dfaa,#b88a3c) !important;"
            f"border-color:transparent !important;box-shadow:0 8px 26px rgba(217,180,108,.4);}}"
            f".st-key-nav_{active} button p{{color:#1b1407 !important;font-weight:600;}}</style>",
            unsafe_allow_html=True,
        )


def footer():
    st.markdown(f'<div class="foot">AURA RESEARCH · DESIGNED &amp; BUILT BY {esc(OWNER_NAME.upper())}</div>', unsafe_allow_html=True)


# =============================================================== pages
def page_welcome():
    name = st.session_state.name.strip()
    hist = st.session_state.history
    sub = "Your private team of four AI researchers is standing by."
    if st.session_state.prev_visit:
        sub += f" Last visit: {ago(st.session_state.prev_visit)}."
    st.markdown(
        flat(
            f'<div class="welcome">{logo(1.7)}'
            f'<div class="hello">{greeting()}</div>'
            f'<h1 class="brand xl">Welcome, {esc(name or "Sir")}</h1>'
            f'<div class="gold-line"></div>'
            f'<p class="sub">{esc(sub)}</p>'
            f'<div><span class="pill"><span class="dot"></span>4 agents online</span>'
            f'<span class="pill">🌐 Live web research</span><span class="pill">⚖️ Pros &amp; cons included</span>'
            f'<span class="pill">📚 {len(hist)} reports saved</span></div></div>'
        ),
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        with st.form("welcome_form", border=False):
            nm = st.text_input("How should we address you?", value=st.session_state.name, placeholder="Your name (optional)")
            enter = st.form_submit_button("Enter the studio  →", use_container_width=True)
        if enter:
            st.session_state.name = nm.strip()
            save_data()
            st.session_state.page = "dashboard"
            st.rerun()
    footer()


def activity_html(hist) -> str:
    today = datetime.now().date()
    counts = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        n = sum(1 for e in hist if str(e.get("time_iso", ""))[:10] == day.isoformat())
        counts.append((day.strftime("%a"), n))
    mx = max([n for _, n in counts] + [1])
    bars = "".join(
        f'<div class="bar-col"><div class="bar-n">{n}</div><div class="bar" style="--h:{max(5, int(n / mx * 100)) if n else 5}%"></div>'
        f'<div class="bar-l">{d}</div></div>'
        for d, n in counts
    )
    return flat(f'<div class="chart">{bars}</div>')


def page_dashboard():
    hist = st.session_state.history
    last = hist[-1] if hist else None
    name = display_name()
    if last:
        sub = f'Last research: <b>{esc(last["topic"])}</b> · {ago(last.get("time_iso"))}'
    else:
        sub = "No research yet. Your first report is one click away."
    visit = f' &nbsp;·&nbsp; Last visit {ago(st.session_state.prev_visit)}' if st.session_state.prev_visit else ""
    st.markdown(
        flat(
            f'<div class="banner tilt"><div><div class="hello">{greeting()}</div>'
            f'<h2>Welcome back, {esc(name)}</h2><div class="sub">{sub}{visit}</div></div>{logo(1.1)}</div>'
        ),
        unsafe_allow_html=True,
    )
    words = sum(len(e["state"]["report"].split()) for e in hist)
    secs = [e.get("seconds", 0) for e in hist if e.get("seconds")]
    avg = f"{round(sum(secs) / len(secs))}s" if secs else "–"
    today_n = sum(1 for e in hist if str(e.get("time_iso", ""))[:10] == datetime.now().date().isoformat())
    cards = "".join(
        f'<div class="stat-card tilt"><div class="num">{v}</div><div class="lbl">{l}</div></div>'
        for v, l in [(len(hist), "Researches"), (f"{words:,}", "Words written"), (avg, "Avg. time"), (today_n, "Today")]
    )
    st.markdown(flat(f'<div class="stat-grid">{cards}</div>'), unsafe_allow_html=True)

    left, right = st.columns([1.15, 1])
    with left:
        with st.container(key="card_last"):
            st.markdown('<div class="h3g">Your last research</div>', unsafe_allow_html=True)
            if last:
                st.markdown(
                    flat(f'<div style="font-size:1.25rem;font-weight:600">{esc(last["topic"])}</div>'
                         f'<div class="muted" style="margin:4px 0 10px 0">{fmt_dt(last.get("time_iso"))} · {ago(last.get("time_iso"))}</div>'
                         f'<div class="sub" style="font-size:.98rem">{esc(snippet(last["state"]["report"]))}</div>'),
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                b1.button("📄 Open report", key="dash_open", on_click=open_entry, args=(last["id"],), use_container_width=True)
                b2.button("🔁 Research again", key="dash_again", on_click=pick_topic, args=(last["topic"],), use_container_width=True)
            else:
                st.markdown('<div class="sub">Nothing yet.</div>', unsafe_allow_html=True)
                st.button("🚀 Start your first research", key="dash_first", on_click=go, args=("research",), use_container_width=True)
    with right:
        with st.container(key="card_activity"):
            st.markdown('<div class="h3g">Activity · last 7 days</div>', unsafe_allow_html=True)
            st.markdown(activity_html(hist), unsafe_allow_html=True)

    with st.container(key="card_recent"):
        st.markdown('<div class="h3g">Recent research</div>', unsafe_allow_html=True)
        if not hist:
            st.markdown('<div class="muted">Your research timeline will appear here.</div>', unsafe_allow_html=True)
        for e in list(reversed(hist))[:5]:
            c1, c2 = st.columns([5, 1], vertical_alignment="center")
            c1.markdown(flat(f'<div class="row"><div class="rt">{esc(e["topic"])}</div>'
                             f'<div class="rm">{fmt_dt(e.get("time_iso"))} · {len(e["state"]["report"].split())} words</div></div>'),
                        unsafe_allow_html=True)
            c2.button("Open", key=f"dash_r_{e['id']}", on_click=open_entry, args=(e["id"],), use_container_width=True)

    q1, q2, q3 = st.columns(3)
    q1.button("🚀 New research", key="q_new", on_click=go, args=("research",), use_container_width=True)
    q2.button("🧠 Meet the agents", key="q_agents", on_click=go, args=("agents",), use_container_width=True)
    q3.button("🕘 Full history", key="q_hist", on_click=go, args=("history",), use_container_width=True)
    footer()


AGENTS = [
    {
        "id": "search", "icon": "🔍", "name": "Search Agent", "role": "The Scout",
        "tag": "Scans the live web for recent, reliable information on your topic.",
        "input": "Your research topic", "output": "A list of sources with summaries and links", "tool": "Web search tool",
        "steps": [
            ("Receives your topic", "Your question is passed to the agent as the research brief."),
            ("Plans the search", "It decides which queries will surface recent and detailed material."),
            ("Calls the web-search tool", "Live results are pulled from the internet, not from old training data."),
            ("Filters the results", "It favours recent, credible pages and drops weak or repeated ones."),
            ("Hands over the findings", "Titles, snippets and URLs go to the Reader agent."),
        ],
    },
    {
        "id": "reader", "icon": "📖", "name": "Reader Agent", "role": "The Investigator",
        "tag": "Opens the most promising page and digs out the full detail.",
        "input": "Search results from the Scout", "output": "Deep content from the best source", "tool": "Web scraping tool",
        "steps": [
            ("Studies the search results", "It reads through everything the Search agent found."),
            ("Picks the best URL", "The single most relevant and informative page is chosen."),
            ("Scrapes the page", "The scrape tool opens the page and downloads its content."),
            ("Extracts what matters", "Menus, ads and clutter are ignored, the real text is kept."),
            ("Passes the material on", "Detailed content is delivered to the Writer."),
        ],
    },
    {
        "id": "writer", "icon": "✍️", "name": "Writer Agent", "role": "The Author",
        "tag": "Turns raw research into a clear, structured report.",
        "input": "Search results + scraped content", "output": "A complete written report", "tool": "Gemini language model",
        "steps": [
            ("Combines all research", "Search findings and scraped detail are merged into one brief."),
            ("Builds the structure", "It outlines the report so the story flows logically."),
            ("Drafts every section", "Facts are written up in clean, readable language."),
            ("Polishes the tone", "Wording is tightened for clarity and professionalism."),
            ("Delivers the report", "The finished draft goes to the Critic for review."),
        ],
    },
    {
        "id": "critic", "icon": "🧐", "name": "Critic Agent", "role": "The Editor",
        "tag": "Reviews the report like a strict editor and says how to improve it.",
        "input": "The written report", "output": "Feedback: strengths and improvements", "tool": "Gemini language model",
        "steps": [
            ("Reads the full report", "The draft is examined from start to finish."),
            ("Checks quality", "Clarity, structure, depth and gaps are assessed."),
            ("Spots weaknesses", "Anything vague, missing or weak is flagged."),
            ("Highlights strengths", "What works well is noted so you can trust it."),
            ("Returns the verdict", "You get honest feedback alongside the final report."),
        ],
    },
]


def page_agents():
    st.markdown(
        flat('<div class="strip tilt"><div class="t">Meet your four agents</div>'
             '<div class="sub" style="font-size:1rem">Switch between them to see exactly what each one does, step by step.</div></div>'),
        unsafe_allow_html=True,
    )
    cols = st.columns(4)
    for col, a in zip(cols, AGENTS):
        col.button(f'{a["icon"]}  {a["name"]}', key=f'agent_{a["id"]}', on_click=select_agent, args=(a["id"],), use_container_width=True)
    sel = st.session_state.agent
    st.markdown(
        f"<style>.st-key-agent_{sel} button{{background:linear-gradient(135deg,#f3dfaa,#b88a3c) !important;border-color:transparent !important;"
        f"box-shadow:0 10px 30px rgba(217,180,108,.45);transform:translateY(-3px);}}"
        f".st-key-agent_{sel} button p{{color:#1b1407 !important;font-weight:600;}}</style>",
        unsafe_allow_html=True,
    )
    a = next(x for x in AGENTS if x["id"] == sel)

    nodes = ""
    for i, x in enumerate(AGENTS):
        nodes += f'<div class="node {"on" if x["id"] == sel else ""}">{x["icon"]}</div>'
        if i < len(AGENTS) - 1:
            nodes += '<div class="link"></div>'
    st.markdown(flat(f'<div class="flow">{nodes}</div>'), unsafe_allow_html=True)

    steps = "".join(
        f'<div class="tl-step" style="--i:{i}"><div class="tl-num">{i + 1}</div>'
        f'<div><div class="tl-t">{esc(t)}</div><div class="tl-d">{esc(d)}</div></div></div>'
        for i, (t, d) in enumerate(a["steps"])
    )
    with st.container(key="card_agent_detail"):
        st.markdown(
            flat(
                f'<div class="a-head"><div class="a-icon">{a["icon"]}</div><div><div class="a-name">{esc(a["name"])}</div>'
                f'<div class="hello" style="margin:0">{esc(a["role"])}</div></div></div>'
                f'<p class="sub" style="margin:6px 0 10px 0">{esc(a["tag"])}</p>'
                f'<span class="chip">📥 Input: <b>{esc(a["input"])}</b></span>'
                f'<span class="chip">📤 Output: <b>{esc(a["output"])}</b></span>'
                f'<span class="chip">🛠 Uses: <b>{esc(a["tool"])}</b></span>'
                f'<div class="h3g" style="margin-top:18px">How it works, step by step</div>{steps}'
            ),
            unsafe_allow_html=True,
        )
    st.button("🚀 Put the agents to work", key="agents_go", on_click=go, args=("research",))
    footer()


def render_insights(entry: dict):
    ins = entry.get("insights")
    if not ins:
        st.markdown('<div class="sub">Insights are not available for this report yet.</div>', unsafe_allow_html=True)
        if st.button("✨ Generate pros, cons & suggestions", key=f"gen_{entry['id']}"):
            with st.spinner("Analysing the report…"):
                entry["insights"] = make_insights(entry["topic"], entry["state"]["report"])
            save_data()
            if entry["insights"] is None:
                st.warning("Could not generate insights. Check your Gemini key or model name (see GEMINI_MODEL in the notes).")
            else:
                st.rerun()
        return

    def items(lst, cls, mark):
        return "".join(f'<div class="pc {cls}" style="animation-delay:{i * .1}s"><span class="mk">{mark}</span><div>{esc(t)}</div></div>'
                       for i, t in enumerate(lst))

    if ins.get("takeaways"):
        st.markdown('<div class="col-t">🔑 Key takeaways</div>' + flat(items(ins["takeaways"], "key", "◆")), unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    c1.markdown('<div class="col-t">✅ Pros</div>' + flat(items(ins.get("pros", []), "pro", "✓")), unsafe_allow_html=True)
    c2.markdown('<div class="col-t">⚠️ Cons &amp; risks</div>' + flat(items(ins.get("cons", []), "con", "!")), unsafe_allow_html=True)
    if ins.get("next_topics"):
        st.markdown('<div class="col-t" style="margin-top:16px">💡 Suggested next research</div>', unsafe_allow_html=True)
        cols = st.columns(len(ins["next_topics"]))
        for i, (col, t) in enumerate(zip(cols, ins["next_topics"])):
            col.button(t, key=f"next_{entry['id']}_{i}", on_click=pick_topic, args=(t,), use_container_width=True)


def render_results(entry: dict):
    s = entry["state"]
    words = len(s["report"].split())
    with st.container(key="card_result"):
        st.markdown(f"### {esc(entry['topic'])}")
        st.markdown(
            flat(f'<div class="stats-line"><div class="stat"><b>{words}</b>words</div>'
                 f'<div class="stat"><b>{entry.get("seconds", "–")}s</b>research time</div>'
                 f'<div class="stat"><b>4/4</b>agents finished</div><div class="stat">🕒 {fmt_dt(entry.get("time_iso"))}</div></div>'),
            unsafe_allow_html=True,
        )
        t1, t2, t3, t4, t5 = st.tabs(["📄 Report", "⚖️ Pros & Cons", "🧐 Critic", "🔍 Sources", "📖 Scraped page"])
        with t1:
            st.markdown(s["report"])
            c1, c2, c3 = st.columns([1, 1, 2])
            c1.download_button("⬇ Markdown", s["report"], file_name="research_report.md", mime="text/markdown",
                               use_container_width=True, key=f"dl_md_{entry['id']}")
            c2.download_button("⬇ Text", s["report"], file_name="research_report.txt", mime="text/plain",
                               use_container_width=True, key=f"dl_txt_{entry['id']}")
            c3.button("✨ New research", key=f"new_{entry['id']}", on_click=new_search, use_container_width=True)
        with t2:
            render_insights(entry)
        with t3:
            st.markdown(s["feedback"])
        with t4:
            st.markdown(s["search_results"])
        with t5:
            st.markdown(s["scraped_content"])


EXAMPLES = ["Solid-state batteries", "How LLM agents work", "Quantum computing progress", "Climate tech startups"]


def page_research():
    name = display_name()
    st.markdown(
        flat(f'<div class="strip tilt"><div class="hello" style="margin-bottom:4px">{greeting()}</div>'
             f'<div class="t">Welcome, {esc(name)}. What shall we investigate today?</div>'
             f'<div class="sub" style="font-size:1rem">Give me a topic and my four agents will search, read, write and review it for you.</div></div>'),
        unsafe_allow_html=True,
    )
    with st.container(key="card_search"):
        with st.form("research_form", border=False):
            st.text_input("Research topic", key="topic_input", placeholder="e.g. The future of solid-state batteries")
            submitted = st.form_submit_button("🚀  Begin research", use_container_width=True)
        st.markdown('<div class="muted" style="margin:10px 0 4px 2px;font-size:.85rem">Or try one of these</div>', unsafe_allow_html=True)
        cols = st.columns(len(EXAMPLES))
        for col, ex in zip(cols, EXAMPLES):
            col.button(ex, key=f"ex_{ex}", on_click=pick_topic, args=(ex,), use_container_width=True)

    run_now = submitted or st.session_state.pop("autorun", False)
    if run_now:
        topic = st.session_state.topic_input.strip()
        if not topic:
            st.warning("Please enter a topic first.")
        else:
            slot = st.empty()
            started = time.time()
            try:
                result = run_pipeline(topic, slot)
                secs = round(time.time() - started)
                with st.spinner("Preparing pros, cons and suggestions…"):
                    ins = make_insights(topic, result["report"])
                entry = {"id": uuid.uuid4().hex[:10], "topic": topic, "time_iso": now_iso(),
                         "seconds": secs, "state": result, "insights": ins}
                st.session_state.history.append(entry)
                st.session_state.current_id = entry["id"]
                save_data()
                slot.empty()
            except Exception as exc:  # noqa: BLE001
                slot.empty()
                st.error(f"Something went wrong while researching: {exc}")

    entry = get_entry(st.session_state.current_id)
    if entry:
        render_results(entry)
    footer()


def page_history():
    hist = st.session_state.history
    st.markdown(
        flat(f'<div class="strip tilt"><div class="t">Research history</div>'
             f'<div class="sub" style="font-size:1rem">{len(hist)} saved report(s). Open any of them or remove the ones you no longer need.</div></div>'),
        unsafe_allow_html=True,
    )
    if not hist:
        st.markdown('<div class="sub" style="text-align:center;margin:30px">Nothing here yet.</div>', unsafe_allow_html=True)
        st.button("🚀 Start researching", key="hist_start", on_click=go, args=("research",))
    for e in reversed(hist):
        c1, c2, c3 = st.columns([6, 1, 1], vertical_alignment="center")
        c1.markdown(
            flat(f'<div class="row tilt"><div class="rt">{esc(e["topic"])}</div>'
                 f'<div class="rm">{fmt_dt(e.get("time_iso"))} · {ago(e.get("time_iso"))} · {len(e["state"]["report"].split())} words</div>'
                 f'<div class="rm" style="margin-top:4px">{esc(snippet(e["state"]["report"], 140))}</div></div>'),
            unsafe_allow_html=True,
        )
        c2.button("Open", key=f"h_open_{e['id']}", on_click=open_entry, args=(e["id"],), use_container_width=True)
        c3.button("🗑", key=f"h_del_{e['id']}", on_click=delete_entry, args=(e["id"],), use_container_width=True, help="Delete")
    if hist:
        st.button("Clear all history", key="hist_clear", on_click=clear_history)
    footer()


# =============================================================== router
if _import_error is not None:
    st.error(f"Could not import agents.py: {_import_error}")
    st.stop()
if not os.getenv("GOOGLE_API_KEY"):
    st.error("GOOGLE_API_KEY is missing. Add it to your `.env` file and restart the app.")
    st.stop()

page = st.session_state.page
if page != "welcome":
    navbar()
{
    "welcome": page_welcome,
    "dashboard": page_dashboard,
    "research": page_research,
    "agents": page_agents,
    "history": page_history,
}.get(page, page_welcome)()