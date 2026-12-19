"""DyadLink "Sense" design system: bright, precise, lab-grade.

One stylesheet for the whole app: tokens, Streamlit chrome, widgets, chat,
the observation drawer and the shared ``sx-*`` components (status chips,
hero, how-it-works cards) used by the pages. Light theme throughout.
"""

GLOBAL_CSS = """
:root {
  color-scheme: light;
  --bg0: #f5f9ff;
  --bg1: #eaf1fb;
  --panel: rgba(255, 255, 255, 0.84);
  --panel-solid: #ffffff;
  --panel-2: rgba(240, 246, 255, 0.9);
  --line: rgba(37, 99, 255, 0.13);
  --line-strong: rgba(37, 99, 255, 0.36);
  --ink: #0b1b33;
  --muted: #52627e;
  --dim: #8a97ad;
  --accent: #2563ff;
  --accent2: #06b6d4;
  --mint: #10b981;
  --violet: #7c5cff;
  --amber: #f59e0b;
  --red: #ef4455;
  --shadow: 0 10px 34px rgba(37, 99, 255, 0.10);
  --shadow-lg: 0 24px 70px rgba(30, 64, 140, 0.16);
  --glow: 0 0 0 1px rgba(37, 99, 255, 0.3), 0 8px 28px rgba(37, 99, 255, 0.22);
  --font-ui: "Inter", "SF Pro Text", "Segoe UI", "PingFang SC", "Hiragino Sans GB",
    "Microsoft YaHei", "Noto Sans CJK SC", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", "SF Mono", "Cascadia Code", "Roboto Mono",
    ui-monospace, Consolas, monospace;
  --drawer-w: min(600px, 94vw);
  /* legacy aliases used by older modules */
  --surface: var(--panel-solid);
  --blue: var(--accent);
  --green: var(--mint);
}

/* ---------- canvas ---------- */
.stApp {
  background:
    radial-gradient(ellipse 55% 38% at 8% -6%, rgba(6, 182, 212, 0.16), transparent 62%),
    radial-gradient(ellipse 50% 40% at 96% 4%, rgba(124, 92, 255, 0.14), transparent 62%),
    radial-gradient(ellipse 70% 50% at 50% 118%, rgba(37, 99, 255, 0.08), transparent 62%),
    linear-gradient(180deg, #f8fbff 0%, var(--bg0) 55%, var(--bg1) 100%);
  color: var(--ink);
  font-family: var(--font-ui);
  -webkit-font-smoothing: antialiased;
  text-rendering: optimizeLegibility;
}
.stApp::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 0;
  background-image:
    linear-gradient(rgba(37, 99, 255, 0.055) 1px, transparent 1px),
    linear-gradient(90deg, rgba(37, 99, 255, 0.055) 1px, transparent 1px);
  background-size: 44px 44px;
  mask-image: radial-gradient(ellipse 85% 70% at 50% 28%, #000 15%, transparent 76%);
  -webkit-mask-image: radial-gradient(ellipse 85% 70% at 50% 28%, #000 15%, transparent 76%);
}
.stApp, .stApp p, .stApp li, .stApp label, .stApp span, .stApp small { color: var(--ink); }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * {
  color: var(--muted) !important;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
  color: var(--ink);
  font-weight: 750;
  letter-spacing: -0.02em;
}
.stApp a { color: var(--accent); }
.stApp hr { border-color: var(--line) !important; }
.stApp code, .stApp pre, .stApp kbd {
  font-family: var(--font-mono) !important;
  background: rgba(37, 99, 255, 0.07);
  color: var(--accent);
  border-radius: 0.4rem;
}

.block-container {
  max-width: 1180px;
  padding: 3.6rem 1.6rem 6.5rem;
  position: relative;
  z-index: 1;
}

/* ---------- chrome ---------- */
[data-testid="stDecoration"],
[data-testid="stMainMenu"],
[data-testid="stToolbarActions"],
footer,
.stDeployButton {
  display: none !important;
  visibility: hidden !important;
}
header[data-testid="stHeader"] {
  background: linear-gradient(180deg, rgba(245, 249, 255, 0.95), rgba(245, 249, 255, 0));
  backdrop-filter: blur(6px);
}
[data-testid="stToolbar"] { background: transparent !important; }
[data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"] button,
button[data-testid="stExpandSidebarButton"] {
  color: var(--accent) !important;
}

/* wordmark, fixed top-right in the header */
header[data-testid="stHeader"]::before {
  content: "DyadLink 伴知";
  position: absolute;
  right: 1.6rem;
  top: 0.8rem;
  font-family: var(--font-ui);
  font-size: 1.2rem;
  font-weight: 800;
  letter-spacing: -0.02em;
  background: linear-gradient(100deg, #0b1b33 0%, var(--accent) 60%, var(--accent2) 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  pointer-events: none;
  z-index: 2;
}
.brandline { display: none !important; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(240, 246, 255, 0.92));
  border-right: 1px solid var(--line);
  backdrop-filter: blur(10px);
}
section[data-testid="stSidebar"] .sidebar-section-label {
  color: var(--ink) !important;
  font-size: 0.875rem;
  font-weight: 400;
  line-height: 1.25;
  margin: 0 0 0.25rem;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
  border-radius: 0.7rem;
  color: var(--muted);
  transition: background 0.14s ease, color 0.14s ease;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
  background: rgba(37, 99, 255, 0.07);
  color: var(--ink);
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
  background: linear-gradient(90deg, rgba(37, 99, 255, 0.14), rgba(37, 99, 255, 0.03));
  box-shadow: inset 3px 0 0 var(--accent);
  color: var(--ink);
  font-weight: 700;
}
section[data-testid="stSidebar"] [data-testid="stExpander"] {
  border: 1px solid var(--line);
  border-radius: 0.8rem;
  background: var(--panel);
}

/* ---------- controls ---------- */
.stApp button[kind="secondary"], .stApp [data-testid="stBaseButton-secondary"] {
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid var(--line-strong);
  color: var(--ink);
  border-radius: 0.8rem !important;
  box-shadow: 0 2px 8px rgba(37, 99, 255, 0.06);
  transition: border-color 0.14s ease, box-shadow 0.14s ease, transform 0.12s ease;
}
.stApp button[kind="secondary"]:hover, .stApp [data-testid="stBaseButton-secondary"]:hover {
  border-color: var(--accent);
  box-shadow: 0 6px 20px rgba(37, 99, 255, 0.18);
  color: var(--accent);
}
.stApp button[kind="primary"], .stApp [data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #2563ff 0%, #06b6d4 100%) !important;
  color: #ffffff !important;
  border: none !important;
  border-radius: 0.8rem !important;
  font-weight: 750;
  box-shadow: 0 8px 24px rgba(37, 99, 255, 0.32);
  transition: transform 0.12s ease, box-shadow 0.14s ease;
}
.stApp button[kind="primary"] *, .stApp [data-testid="stBaseButton-primary"] * { color: #ffffff !important; }
.stApp button[kind="primary"]:hover, .stApp [data-testid="stBaseButton-primary"]:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 32px rgba(37, 99, 255, 0.42);
}
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div,
div[data-testid="stTextInput"] input {
  background: rgba(255, 255, 255, 0.95) !important;
  border-color: var(--line-strong) !important;
  border-radius: 0.7rem !important;
}
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] {
  background: #ffffff !important;
  border: 1px solid var(--line);
}
div[data-testid="stAlert"] {
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid var(--line);
  border-radius: 0.9rem;
}
div[data-testid="stMetric"] {
  padding: 0.95rem 1.05rem;
  border: 1px solid var(--line);
  border-radius: 1rem;
  background: var(--panel);
  box-shadow: var(--shadow);
  backdrop-filter: blur(10px);
}
div[data-testid="stMetricValue"] {
  font-family: var(--font-mono);
  color: var(--accent);
  font-size: clamp(1.4rem, 3vw, 1.9rem);
}
div[data-testid="stMetricLabel"] * { color: var(--muted) !important; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: var(--line);
  border-radius: 1rem;
  background: var(--panel);
}
div[data-testid="stExpander"] {
  border: 1px solid var(--line);
  border-radius: 0.9rem;
  background: var(--panel);
}
[data-testid="stDialog"] > div > div, div[role="dialog"] {
  background: #f8fbff !important;
  border: 1px solid var(--line-strong);
  border-radius: 1.2rem;
  box-shadow: var(--shadow-lg);
}
div[role="dialog"] { width: min(1400px, 97vw) !important; max-width: none !important; }
:focus-visible {
  outline: 2px solid var(--accent) !important;
  outline-offset: 2px !important;
}

/* ---------- typography blocks ---------- */
.page-title {
  margin: 0 0 0.5rem;
  font-size: clamp(1.9rem, 4.4vw, 3rem);
  font-weight: 800;
  letter-spacing: -0.04em;
  line-height: 1.12;
  background: linear-gradient(100deg, #0b1b33 35%, var(--accent) 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}
.page-copy { max-width: 760px; margin: 0; color: var(--muted); font-size: 1.06rem; line-height: 1.7; }
.conversation-copy { color: var(--muted); font-size: 1.15rem; line-height: 1.7; }
.scope-guide-card {
  padding: 1rem 1.1rem;
  border: 1px solid var(--line);
  border-left: 3px solid var(--accent);
  border-radius: 0.9rem;
  background: var(--panel);
  color: var(--ink);
  line-height: 1.65;
}
.crisis-card, .crisis-banner {
  padding: 0.95rem 1.1rem;
  border: 1px solid rgba(239, 68, 85, 0.4);
  border-left: 4px solid var(--red);
  border-radius: 0.9rem;
  background: rgba(239, 68, 85, 0.07);
  color: #7a1626;
  font-weight: 650;
  line-height: 1.65;
}
.crisis-banner { margin-bottom: 1rem; }
.msg-highlight {
  padding: 0.6rem 0.8rem;
  border: 1px solid var(--amber);
  border-radius: 0.7rem;
  background: rgba(245, 158, 11, 0.1);
  box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.12);
}
.obs-flag {
  display: inline-block;
  padding: 0.2rem 0.65rem;
  border: 1px solid currentColor;
  border-radius: 999px;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  line-height: 1.4;
}
.history-entry {
  display: flex; flex-direction: column; gap: 0.2rem;
  margin: 0.45rem 0; padding: 0.85rem 1.05rem;
  border: 1px solid var(--line); border-radius: 0.9rem;
  background: var(--panel);
  box-shadow: var(--shadow);
}
.history-entry .history-meta { color: var(--dim); font-family: var(--font-mono); font-size: 0.82rem; }
.history-entry .history-text { color: var(--ink); font-size: 1.05rem; line-height: 1.6; white-space: pre-wrap; word-break: break-word; }
.history-entry.history-user { border-left: 3px solid var(--violet); }
.history-entry.history-assistant { border-left: 3px solid var(--accent); }

/* ---------- chat ---------- */
@keyframes sxIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
div[data-testid="stChatMessage"] {
  margin: 0.55rem 0;
  padding: 0.8rem 1rem;
  border: 1px solid var(--line);
  border-radius: 1rem;
  background: var(--panel);
  backdrop-filter: blur(10px);
  box-shadow: var(--shadow);
  animation: sxIn 0.32s ease-out;
}
div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
  border-color: rgba(124, 92, 255, 0.35);
  background: linear-gradient(135deg, rgba(124, 92, 255, 0.10), rgba(37, 99, 255, 0.07));
}
div[data-testid="stChatMessage"]:not(:has([data-testid="stChatMessageAvatarUser"])):not(:has([data-testid="chatAvatarIcon-user"])) {
  border-left: 3px solid var(--accent);
}
div[data-testid="stChatMessage"] p { font-size: 1.05rem; line-height: 1.7; }

div[data-testid="stChatInput"],
div[data-testid="stChatInput"] > div,
div[data-testid="stChatInput"] > div > div {
  background: rgba(255, 255, 255, 0.96);
  border-color: var(--line-strong) !important;
  border-radius: 1.2rem !important;
  box-shadow: 0 10px 34px rgba(37, 99, 255, 0.14) !important;
}
div[data-testid="stChatInput"] textarea {
  color: var(--ink) !important;
  font-size: 1.05rem !important;
  outline: none !important;
}
div[data-testid="stChatInput"] textarea::placeholder { color: var(--dim) !important; }
div[data-testid="stChatInput"] *:focus-visible { outline: none !important; }
div[data-testid="stChatInput"]:focus-within,
div[data-testid="stChatInput"]:focus-within > div,
div[data-testid="stChatInput"]:focus-within > div > div {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 1px rgba(37, 99, 255, 0.5), 0 12px 40px rgba(37, 99, 255, 0.24) !important;
}
div[data-testid="stChatInput"] button { border-radius: 0.8rem !important; }
[data-testid="stBottom"], [data-testid="stBottom"] > div { background: transparent !important; }
[data-testid="stBottom"]::before {
  content: "";
  position: absolute;
  inset: -2.2rem 0 0 0;
  background: linear-gradient(180deg, transparent, rgba(245, 249, 255, 0.95) 60%);
  pointer-events: none;
}

/* bottom bar: [ chat input ............ ( + ) ] */
[data-testid="stBottomBlockContainer"] > [data-testid="stVerticalBlock"] {
  display: flex !important; flex-direction: row !important;
  align-items: flex-end !important; gap: 0.6rem !important; flex-wrap: nowrap !important;
}
[data-testid="stBottomBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(.st-key-plus_menu) {
  flex: 0 0 auto !important; width: auto !important;
}
[data-testid="stBottomBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:has([data-testid="stChatInput"]) {
  flex: 1 1 auto !important; min-width: 0 !important; width: auto !important;
}
.st-key-plus_menu button[data-testid="stPopoverButton"] [aria-hidden="true"] { display: none !important; }
.st-key-plus_menu button[data-testid="stPopoverButton"] {
  width: 3.1rem !important; height: 3.1rem !important; min-height: 3.1rem !important;
  display: inline-flex !important; align-items: center !important; justify-content: center !important;
  border-radius: 50% !important; padding: 0 !important;
  border: 1px solid var(--line-strong) !important;
  background: #ffffff !important;
  color: var(--accent) !important;
  box-shadow: 0 8px 26px rgba(37, 99, 255, 0.2);
  transition: transform 0.14s ease, box-shadow 0.14s ease !important;
}
.st-key-plus_menu button[data-testid="stPopoverButton"]:hover {
  transform: translateY(-2px) rotate(90deg);
  box-shadow: var(--glow);
}
.st-key-plus_menu button[data-testid="stPopoverButton"] span[role="img"] {
  font-size: 1.7rem !important; line-height: 1 !important; color: var(--accent);
  display: inline-flex !important; align-items: center !important; justify-content: center !important;
  margin: 0 !important; padding: 0 !important;
}
.st-key-plus_menu button[data-testid="stPopoverButton"] > div,
.st-key-plus_menu button[data-testid="stPopoverButton"] p {
  display: inline-flex !important; align-items: center !important; justify-content: center !important;
  margin: 0 !important; padding: 0 !important; line-height: 1 !important;
}
div[data-testid="stPopoverBody"] {
  min-width: 19rem;
  width: 19rem !important;
  max-width: 19rem !important;
  background: rgba(255, 255, 255, 0.97) !important;
  border: 1px solid var(--line-strong) !important;
  border-radius: 1rem !important;
  box-shadow: var(--shadow-lg);
}
div[data-testid="stPopoverBody"] .stButton button {
  min-height: 3rem !important;
  border-radius: 0.8rem !important;
  border: 1px solid var(--line-strong) !important;
  background: linear-gradient(135deg, rgba(37, 99, 255, 0.08), rgba(6, 182, 212, 0.08)) !important;
  color: var(--ink) !important;
  font-weight: 650;
  justify-content: flex-start;
}
div[data-testid="stPopoverBody"] .stButton button * { color: var(--ink) !important; }
div[data-testid="stPopoverBody"] .stButton button:hover {
  box-shadow: 0 8px 22px rgba(37, 99, 255, 0.22);
  border-color: var(--accent) !important;
}
div[data-testid="stPopoverBody"] .stButton button:disabled { opacity: 0.45; box-shadow: none; }

.st-key-summary_button button {
  min-height: 3.4rem !important;
  font-size: 1.1rem !important;
}

/* audio input (legacy mic widget) */
button[data-testid="stAudioInputActionButton"] {
  width: 3.6rem !important; min-width: 3.6rem !important;
  height: 3.6rem !important; min-height: 3.6rem !important;
  border: none !important;
  border-radius: 50% !important;
  background: linear-gradient(135deg, #2563ff, #06b6d4) !important;
  color: #ffffff !important;
  box-shadow: 0 8px 26px rgba(37, 99, 255, 0.34);
}
button[data-testid="stAudioInputActionButton"]:disabled {
  background: #e3eaf6 !important; color: var(--dim) !important; box-shadow: none;
}

/* ---------- observation drawer ---------- */
.st-key-obs_drawer_btn {
  position: fixed; right: 0; top: 40vh; z-index: 1002;
  width: 2.8rem !important; max-width: 2.8rem !important;
  padding: 0 !important; margin: 0 !important;
  transition: right 0.28s ease;
}
.st-key-obs_drawer_btn.st-key-obs_drawer_btn > div,
.st-key-obs_drawer_btn.st-key-obs_drawer_btn .stButton {
  width: 100% !important; margin: 0 !important;
}
body .st-key-obs_drawer_btn.st-key-obs_drawer_btn button {
  display: flex; align-items: center; justify-content: center;
  min-height: 9.5rem; width: 100% !important; margin: 0 !important;
  padding: 0.9rem 0.3rem;
  border: none !important;
  border-radius: 0.9rem 0 0 0.9rem !important;
  border-top-right-radius: 0 !important;
  border-bottom-right-radius: 0 !important;
  background: linear-gradient(180deg, #2563ff, #06b6d4) !important;
  color: #fff !important;
  font-family: var(--font-mono);
  font-size: 0.85rem; font-weight: 700; letter-spacing: 0.2em;
  writing-mode: vertical-rl;
  box-shadow: -8px 6px 28px rgba(37, 99, 255, 0.34);
}
.st-key-obs_drawer_btn.st-key-obs_drawer_btn button * { color: #fff !important; }
.st-key-obs_drawer_btn.st-key-obs_drawer_btn button:hover { box-shadow: -10px 8px 34px rgba(37, 99, 255, 0.5); }
.obs-open-marker { display: none; }
.st-key-observation_drawer {
  position: fixed; top: 0; right: 0; height: 100dvh; width: var(--drawer-w);
  padding: 4.4rem 1.1rem 1.4rem;
  border-left: 1px solid var(--line-strong);
  background: rgba(250, 252, 255, 0.98);
  box-shadow: -24px 0 70px rgba(30, 64, 140, 0.2);
  transform: translateX(108%);
  transition: transform 0.3s cubic-bezier(.2, .8, .2, 1);
  overflow-y: auto; z-index: 999;
}
body:has(.obs-open-marker) .st-key-observation_drawer { transform: translateX(0); }
body:has(.obs-open-marker) .st-key-obs_drawer_btn { right: var(--drawer-w); }

/* ---------- sx components ---------- */
.sx-status { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0 0 1.1rem; }
.sx-chip {
  display: inline-flex; align-items: center; gap: 0.45rem;
  padding: 0.28rem 0.7rem;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.85);
  box-shadow: 0 2px 10px rgba(37, 99, 255, 0.06);
  font-family: var(--font-mono);
  font-size: 0.72rem; letter-spacing: 0.04em;
  color: var(--muted);
  backdrop-filter: blur(8px);
}
.sx-chip b { color: var(--ink); font-weight: 650; }
.sx-dot {
  width: 0.45rem; height: 0.45rem; border-radius: 50%;
  background: var(--mint);
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18);
  animation: sxPulse 2.2s ease-in-out infinite;
}
.sx-dot.cy { background: var(--accent2); box-shadow: 0 0 0 3px rgba(6, 182, 212, 0.18); }
.sx-dot.vi { background: var(--violet); box-shadow: 0 0 0 3px rgba(124, 92, 255, 0.18); }
@keyframes sxPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }

.sx-hero {
  position: relative;
  display: grid;
  grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
  align-items: center;
  gap: 1.2rem;
  overflow: hidden;
  padding: clamp(1.4rem, 3.4vw, 2.6rem);
  margin-bottom: 1.2rem;
  border: 1px solid var(--line-strong);
  border-radius: 1.5rem;
  background:
    radial-gradient(ellipse 60% 80% at 88% 50%, rgba(37, 99, 255, 0.10), transparent 70%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.96), rgba(238, 245, 255, 0.92));
  box-shadow: var(--shadow-lg), inset 0 1px 0 #fff;
}
.sx-hero::after {
  content: "";
  position: absolute; left: 0; right: 0; top: 0; height: 2px;
  background: linear-gradient(90deg, transparent, var(--accent), var(--accent2), transparent);
  opacity: 0.8;
}
.sx-eyebrow {
  display: inline-flex; align-items: center; gap: 0.55rem;
  font-family: var(--font-mono);
  font-size: 0.74rem; letter-spacing: 0.16em;
  color: var(--accent);
  margin-bottom: 0.9rem;
}
.sx-hero-title {
  margin: 0 0 0.8rem;
  font-size: clamp(1.45rem, 3.8vw, 2.9rem);
  font-weight: 800;
  line-height: 1.14;
  letter-spacing: -0.035em;
  color: var(--ink);
}
.sx-hero-title em {
  font-style: normal;
  background: linear-gradient(100deg, var(--accent), var(--accent2) 55%, var(--violet));
  -webkit-background-clip: text; background-clip: text;
  -webkit-text-fill-color: transparent;
}
.sx-hero-copy { margin: 0 0 1.1rem; color: var(--muted); font-size: 1.02rem; line-height: 1.75; max-width: 34rem; }
.sx-hero-viz { background: url("app/static/sense_hero.svg") center / contain no-repeat; position: relative; aspect-ratio: 1 / 1; max-height: 24rem; margin-left: auto; width: 100%; }
.st-key-hero_actions { margin: -0.2rem 0 1.1rem; }
@media (max-width: 860px) {
  .sx-hero { grid-template-columns: 1fr; }
  .sx-hero-viz { max-height: 16rem; margin: 0 auto; }
}

.sx-section {
  display: flex; align-items: center; gap: 0.7rem;
  margin: 1.4rem 0 0.7rem;
  font-family: var(--font-mono); font-size: 0.72rem; letter-spacing: 0.2em; color: var(--accent);
  text-transform: uppercase;
}
.sx-section::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, var(--line-strong), transparent); }
.sx-cards {
  display: grid; grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 0.8rem; margin: 0 0 1.2rem;
}
.sx-card {
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 1rem;
  background: #ffffff;
  box-shadow: var(--shadow);
  transition: border-color 0.18s ease, transform 0.18s ease, box-shadow 0.18s ease;
}
.sx-card:hover { border-color: var(--line-strong); transform: translateY(-3px); box-shadow: 0 18px 48px rgba(37, 99, 255, 0.18); }
.sx-card-img { aspect-ratio: 16 / 10; background-size: cover; background-position: center; border-bottom: 1px solid var(--line); }
.sx-ci1 { background-image: url("app/static/cards/c1.svg"); }
.sx-ci2 { background-image: url("app/static/cards/c2.svg"); }
.sx-ci3 { background-image: url("app/static/cards/c3.svg"); }
.sx-ci4 { background-image: url("app/static/cards/c4.svg"); }
.sx-ci5 { background-image: url("app/static/cards/c5.svg"); }
.sx-card-body { padding: 0.7rem 0.85rem 0.85rem; }
.sx-card-k { font-family: var(--font-mono); font-size: 0.62rem; letter-spacing: 0.2em; color: var(--accent); }
.sx-card-t { margin: 0.25rem 0 0.15rem; font-size: 0.98rem; font-weight: 750; color: var(--ink); line-height: 1.3; }
.sx-card-d { font-size: 0.82rem; line-height: 1.5; color: var(--muted); }
@media (max-width: 1100px) { .sx-cards { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
@media (max-width: 700px) {
  .sx-cards { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; gap: 0.7rem; padding-bottom: 0.4rem; }
  .sx-card { flex: 0 0 72%; scroll-snap-align: start; }
}

/* topic prompt */
.st-key-topic_card {
  border: 1px solid var(--line-strong) !important;
  border-radius: 1rem !important;
  background: linear-gradient(135deg, rgba(37, 99, 255, 0.07), rgba(124, 92, 255, 0.06)) !important;
}

/* consent */
.st-key-consent_panel {
  display: flex; min-height: 70vh; max-width: 960px;
  flex-direction: column; justify-content: center;
  margin: 2vh auto; padding: clamp(1.2rem, 3.5vw, 2.6rem);
  border: 1px solid var(--line-strong);
  border-radius: 1.5rem;
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.97), rgba(238, 245, 255, 0.95));
  box-shadow: var(--shadow-lg), inset 0 1px 0 #fff;
  position: relative; z-index: 1;
}
.st-key-consent_panel::after {
  content: "";
  position: absolute; right: -4%; top: 4%; bottom: 4%; width: 46%;
  background: url("app/static/sense_hero.svg") center / contain no-repeat;
  opacity: 0.45; pointer-events: none; z-index: 0;
}
.st-key-consent_panel > * { position: relative; z-index: 1; }
.st-key-consent_panel [data-testid="stSelectbox"] { max-width: 17rem; }
.consent-title {
  margin: 0 0 0.8rem;
  font-size: clamp(1.9rem, 4.6vw, 3rem);
  font-weight: 800; letter-spacing: -0.035em; line-height: 1.15;
  color: var(--ink);
}
.consent-copy { color: var(--muted); font-size: 1.1rem; line-height: 1.75; }
.consent-hero-img { display: none; }

@media (max-width: 700px) {
  .block-container { padding: 3.4rem 0.8rem 6.5rem; }
  div[data-testid="stHorizontalBlock"] { flex-direction: column; gap: 0.65rem; }
  div[data-testid="column"] { width: 100% !important; flex: 1 1 100% !important; }
  .st-key-obs_drawer_btn { top: 30vh; }
  :root { --drawer-w: min(380px, 96vw); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    scroll-behavior: auto !important;
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}


/* ---------- consent: elder-scale ---------- */
.st-key-consent_panel {
  font-size: 1.22rem;
}
.st-key-consent_panel p,
.st-key-consent_panel li,
.st-key-consent_panel label,
.st-key-consent_panel [data-testid="stMarkdownContainer"] p {
  font-size: 1.22rem !important;
  line-height: 1.75 !important;
}
.st-key-consent_panel .consent-title {
  font-size: clamp(1.9rem, 4.5vw, 2.6rem) !important;
}
/* checkbox rows become big touch targets */
.st-key-consent_panel [data-testid="stCheckbox"] {
  padding: 0.85rem 1rem;
  margin: 0.35rem 0;
  border: 2px solid rgba(37, 99, 255, 0.35);
  border-radius: 0.9rem;
  background: #fff;
}
.st-key-consent_panel [data-testid="stCheckbox"]:has(input:checked) {
  border-color: #2563ff;
  background: rgba(37, 99, 255, 0.06);
}
.st-key-consent_panel [data-testid="stCheckbox"] label {
  cursor: pointer;
}
.st-key-consent_panel button {
  min-height: 3.4rem !important;
  font-size: 1.2rem !important;
  font-weight: 700 !important;
}

/* mobile: keep the fixed composer from covering content (safe-area aware) */
@media (max-width: 640px) {
  .stMainBlockContainer {
    padding-bottom: calc(7.5rem + env(safe-area-inset-bottom, 0px)) !important;
  }
}

"""
CONTRAST_CSS = """
:root { --ink: #000000 !important; --muted: #1a1a1a !important; --line: rgba(0,0,0,0.5) !important; --line-strong: #000000 !important; }
.stApp { background: #ffffff !important; }
.stApp::before { display: none; }
"""
