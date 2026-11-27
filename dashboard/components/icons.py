"""
Design system for the Smart Ambulance dashboard (VectorLab UX rules).

Surfaces follow 60-30-10 (L0 canvas, L1 sidebar / panels / tables, one green
accent for interactive elements). Type is Barlow at weights 400 / 500 / 600
with 12 / 14 / 16 px tiers and a Minor Third heading scale. Spacing snaps to
4 / 8 px. Hit targets are 44 px, the focus ring is 2 px accent, and status
colours are the traffic-signal triad (go / caution / stop).
Zero emojis. Vector icons below; theme CSS and render helpers after them.
Design tokens are mirrored in dashboard/.streamlit/config.toml.
"""

# SVG Vector Icons (ViewBox 0 0 24 24, stroke-width 2, stroke-linecap round, stroke-linejoin round)

SVG_AMBULANCE = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 10H6"/><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.28a1 1 0 0 0-.684-.948l-2.434-.811a2 2 0 0 1-1.382-1.897V8a2 2 0 0 0-2-2h-1v12h1"/><path d="M8 8v4"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>'''

SVG_HOSPITAL = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 6v4"/><path d="M14 14h-4"/><path d="M14 18h-4"/><path d="M14 8h-4"/><path d="M18 12h-4"/><path d="M6 12h4"/><path d="M3 21h18"/><path d="M5 21V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16"/></svg>'''

SVG_TRAFFIC_LIGHT = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="8" height="20" x="8" y="2" rx="2"/><circle cx="12" cy="6" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="12" cy="18" r="1.5"/></svg>'''

SVG_ROUTE = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg>'''

SVG_SPEEDOMETER = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>'''

SVG_ALERT = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'''

SVG_CHECK = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'''

SVG_CROSS = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>'''

SVG_PLAY = '''<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg>'''

SVG_PAUSE = '''<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/></svg>'''

SVG_REFRESH = '''<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/></svg>'''

SVG_CHART = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/></svg>'''

SVG_CAMERA = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/></svg>'''

SVG_DATABASE = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>'''

SVG_SETTINGS = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>'''

SVG_SHIELD = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'''

SVG_CLOCK = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'''

SVG_MAP_PIN = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>'''

SVG_ECG = '''<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>'''

SVG_CPU = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>'''

SVG_WIFI = '''<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>'''

GLOBAL_LIGHT_THEME_CSS = r"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&display=swap');

    /* ==========================================================================
       DASHBOARD DESIGN TOKENS (VectorLab UX rules)
       - 60-30-10: L0 canvas, L1 structural (sidebar, panels, tables), one accent
       - Type: one family, weights 400 / 500 / 600, sizes 12 / 14 / 16 + Minor Third headings
       - Spacing: 4 / 8 / 12 / 16 / 24 / 32 / 48
       - Viewports: 375 / 768 / 1280; hit targets 44px; focus ring 2px accent
       - Status colours (go / caution / stop) stay small and semantic
       Tokens are mirrored in .streamlit/config.toml.
       ========================================================================== */
    :root {
        --surface-l0: #F3F5F1;
        --surface-l1: #FFFFFF;
        --surface-muted: #E9EDE8;
        --foreground: #14281F;
        --text-2: #4B5F55;
        --text-3: #5C6E64;
        --border-l1: #DCE2DD;
        --border-input: #7E8E84;
        --accent: #0B5B3A;
        --accent-hover: #084A2F;
        --accent-tint: #E3F0E8;
        --go: #0E7C47;       --go-fill: #1A9A5B;       --go-tint: #E6F3EA;
        --caution: #8F5200;  --caution-fill: #F2A900;  --caution-tint: #FBF1DA;
        --stop: #C62828;     --stop-fill: #D93A2B;      --stop-tint: #FBEAE7;

        --font-ui: 'Barlow', 'Segoe UI', system-ui, sans-serif;
        --w-regular: 400;
        --w-medium: 500;
        --w-semibold: 600;
        --text-meta: 0.75rem;
        --text-secondary: 0.875rem;
        --text-body: 1rem;
        --text-h4: 1.2rem;
        --text-h3: 1.44rem;
        --text-h2: 1.728rem;
        --text-h1: 2.074rem;
        --leading-display: 1.15;
        --leading-heading: 1.25;
        --leading-body: 1.55;
        --leading-meta: 1.4;

        --space-1: 4px;
        --space-2: 8px;
        --space-3: 12px;
        --space-4: 16px;
        --space-6: 24px;
        --space-8: 32px;
        --space-12: 48px;
        --prose-max: 72ch;

        --vp-narrow: 375px;
        --vp-medium: 768px;
        --vp-wide: 1280px;
        --hit: 44px;
        --radius: 4px;

        --motion-100: 100ms;
        --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
    }

    /* ---- Stability: no grey-out on rerun; motion is opt-in per component ---- */
    *, *::before, *::after {
        animation: none !important;
        transition: none !important;
    }
    @media (prefers-reduced-motion: no-preference) {
        /* functional loop: the spinner shows work in progress */
        [data-testid="stSpinner"] *, [data-testid="stStatusWidget"] * {
            animation: revert !important;
        }
    }
    [data-stale="true"], .element-container, .stMarkdown, .stPlotlyChart {
        opacity: 1 !important;
        filter: none !important;
    }
    html { overflow-y: scroll !important; overflow-x: hidden !important; }

    /* ---- Streamlit chrome ---- */
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
    }

    /* ---- L0 canvas ---- */
    html, body, .stApp {
        background: var(--surface-l0) !important;
        color: var(--foreground);
    }
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: transparent !important;
    }
    /* one family everywhere; :where() keeps specificity at zero so component rules can override */
    .stApp :where(*:not([data-testid="stIconMaterial"]):not(svg):not(svg *):not(pre):not(pre *):not(canvas)) {
        font-family: var(--font-ui) !important;
    }

    /* ---- Type ---- */
    html, body, .stApp { font-size: var(--text-body); line-height: var(--leading-body); font-weight: var(--w-regular); }
    h1, h2, h3, h4, h5, h6,
    [data-testid="stHeading"] h1, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
        color: var(--foreground) !important;
        letter-spacing: 0 !important;
        text-transform: none !important;
        font-weight: var(--w-semibold) !important;
    }
    h1, .stMarkdown h1 { font-size: var(--text-h1) !important; line-height: var(--leading-display) !important; margin: var(--space-1) 0 var(--space-3) !important; }
    h2, .stMarkdown h2 { font-size: var(--text-h2) !important; line-height: var(--leading-heading) !important; margin: var(--space-6) 0 var(--space-2) !important; }
    h3, .stMarkdown h3 { font-size: var(--text-h3) !important; line-height: var(--leading-heading) !important; margin: var(--space-6) 0 var(--space-2) !important; }
    h4, .stMarkdown h4 { font-size: var(--text-h4) !important; line-height: var(--leading-heading) !important; margin: var(--space-2) 0 var(--space-1) !important; font-weight: var(--w-medium) !important; }
    .stMarkdown p, [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li {
        font-size: var(--text-secondary) !important;
        line-height: var(--leading-body) !important;
        color: var(--text-2) !important;
        margin-bottom: var(--space-2) !important;
        max-width: var(--prose-max);
    }
    label, [data-testid="stWidgetLabel"] p {
        font-size: var(--text-secondary) !important;
        font-weight: var(--w-medium) !important;
        line-height: var(--leading-body) !important;
        color: var(--text-2) !important;
        letter-spacing: 0 !important;
        text-transform: none !important;
        max-width: none;
    }
    [data-testid="stCaptionContainer"] { opacity: 1 !important; }
    small, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
        font-size: var(--text-meta) !important;
        line-height: var(--leading-meta) !important;
        color: var(--text-3) !important;
        font-weight: var(--w-regular) !important;
    }
    b, strong { font-weight: var(--w-semibold) !important; }
    th { font-weight: var(--w-semibold) !important; }
    [data-testid="stMarkdownContainer"] table th, [data-testid="stMarkdownContainer"] table td {
        font-size: var(--text-secondary) !important;
        line-height: var(--leading-body) !important;
    }
    code, kbd {
        font-family: var(--font-ui) !important;
        font-weight: var(--w-medium) !important;
        font-size: inherit !important;
        background: none !important;
        color: inherit !important;
        border: 0 !important;
        padding: 0 !important;
    }
    pre, pre code {
        font-family: Consolas, 'Cascadia Mono', monospace !important;
        font-size: var(--text-secondary) !important;
        font-weight: var(--w-regular) !important;
    }
    a { color: var(--accent); }

    /* ---- Layout: cap the page, not the shell ---- */
    [data-testid="stMainBlockContainer"] {
        max-width: var(--vp-wide) !important;
        padding: var(--space-6) var(--space-8) var(--space-12) var(--space-8) !important;
    }
    [data-testid="stVerticalBlock"] { gap: var(--space-4); }
    hr { border-color: var(--border-l1) !important; margin: var(--space-6) 0 !important; }
    [data-testid="stHeaderActionElements"] { display: none !important; }

    /* ---- L1 containers that Streamlit draws ---- */
    [data-testid="stForm"],
    [data-testid="stExpander"] {
        padding: var(--space-4) !important;
        background: var(--surface-l1) !important;
        border: 1px solid var(--border-l1) !important;
        border-radius: var(--radius) !important;
        box-shadow: none !important;
    }
    [data-testid="stExpander"] { padding: 0 !important; }
    [data-testid="stExpander"] summary { min-height: var(--hit); padding: 0 var(--space-4); }
    [data-testid="stExpander"] summary p { font-size: var(--text-secondary) !important; font-weight: var(--w-medium) !important; color: var(--foreground) !important; }

    /* ==========================================================================
       FOCUS: one ring for everything, 2px accent with 2px offset
       ========================================================================== */
    a:focus-visible, button:focus-visible, summary:focus-visible, [role="tab"]:focus-visible,
    [role="switch"]:focus-visible, [role="checkbox"]:focus-visible, [role="radio"]:focus-visible,
    [role="slider"]:focus-visible, [tabindex]:focus-visible {
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px !important;
        box-shadow: none !important;
    }
    input:focus-visible, textarea:focus-visible { outline: none !important; }
    [data-baseweb="input"]:focus-within, [data-baseweb="base-input"]:focus-within,
    [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within {
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px !important;
        border-color: var(--accent) !important;
    }

    /* ==========================================================================
       SIDEBAR: L1 structural surface; accent only on the active destination
       ========================================================================== */
    section[data-testid="stSidebar"] {
        background: var(--surface-l1) !important;
        border-right: 1px solid var(--border-l1) !important;
    }
    section[data-testid="stSidebar"] > div:first-child,
    [data-testid="stSidebarContent"] { background: transparent !important; }
    [data-testid="stSidebarHeader"] { height: var(--space-2) !important; min-height: 0 !important; padding: 0 !important; }
    @media (min-width: 768px) {
        section[data-testid="stSidebar"] {
            min-width: 256px !important;
            max-width: 256px !important;
            width: 256px !important;
            transform: none !important;
        }
        [data-testid="stSidebarCollapseButton"] { display: none !important; }
    }
    [data-testid="stSidebarNav"] { padding: var(--space-3) var(--space-3) var(--space-6) var(--space-3) !important; }
    [data-testid="stSidebarNav"]::before {
        content: "Karur green\A corridor";
        white-space: pre-line;
        display: block;
        margin: 0 0 var(--space-4) 0;
        padding: 0 var(--space-3) var(--space-4) var(--space-3);
        font-size: var(--text-h4);
        font-weight: var(--w-semibold);
        line-height: var(--leading-heading);
        color: var(--foreground);
        border-bottom: 1px solid var(--border-l1);
    }
    [data-testid="stSidebarNavItems"] { gap: var(--space-1) !important; margin: 0 !important; padding: 0 !important; }
    [data-testid="stSidebarNavItems"] li, [data-testid="stSidebarNavLinkContainer"] { margin: 0 !important; padding: 0 !important; }
    [data-testid="stSidebarContent"] { padding: var(--space-2) 0 !important; }
    [data-testid="stSidebarNavLink"] {
        display: flex !important;
        align-items: center !important;
        min-height: var(--hit) !important;
        margin: 0 !important;
        padding: 0 var(--space-3) !important;
        background: transparent !important;
        border-radius: var(--radius) !important;
        box-shadow: none !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] p {
        color: var(--text-2) !important;
        font-size: var(--text-secondary) !important;
        font-weight: var(--w-medium) !important;
        line-height: var(--leading-body) !important;
        margin: 0 !important;
        white-space: nowrap !important;
        max-width: none;
    }
    [data-testid="stSidebarNavLink"]:hover { background: var(--surface-muted) !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover p { color: var(--foreground) !important; }
    [data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--accent-tint) !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] p { color: var(--accent) !important; font-weight: var(--w-semibold) !important; }
    /* the entry script is called "app"; show it under its real name */
    [data-testid="stSidebarNavItems"] li:first-child a > span { display: none !important; }
    [data-testid="stSidebarNavItems"] li:first-child a::after {
        content: "Operations overview";
        font-size: var(--text-secondary);
        font-weight: var(--w-medium);
        line-height: var(--leading-body);
        color: var(--text-2);
        white-space: nowrap;
    }
    [data-testid="stSidebarNavItems"] li:first-child a:hover::after { color: var(--foreground); }
    [data-testid="stSidebarNavItems"] li:first-child a[aria-current="page"]::after { color: var(--accent); font-weight: var(--w-semibold); }

    /* ==========================================================================
       CONTROLS (44px hit targets, verb-first labels live in the pages)
       ========================================================================== */
    [data-testid^="stBaseButton"],
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] button {
        border-radius: var(--radius) !important;
        font-size: var(--text-secondary) !important;
        font-weight: var(--w-medium) !important;
        min-height: var(--hit) !important;
        min-width: var(--hit) !important;
        padding: var(--space-2) var(--space-4) !important;
        box-shadow: none !important;
    }
    [data-testid^="stBaseButton"] p, .stButton > button p { margin: 0 !important; line-height: 1.5 !important; max-width: none; }
    [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"], button[kind="primary"] {
        background: var(--accent) !important;
        border: 1px solid var(--accent) !important;
    }
    [data-testid="stBaseButton-primary"] *, [data-testid="stBaseButton-primaryFormSubmit"] *, button[kind="primary"] *,
    [data-testid="stBaseButton-primary"] [data-testid="stMarkdownContainer"] p, [data-testid="stBaseButton-primaryFormSubmit"] [data-testid="stMarkdownContainer"] p,
    button[kind="primary"] [data-testid="stMarkdownContainer"] p { color: #FFFFFF !important; }
    [data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover, button[kind="primary"]:hover {
        background: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
    }
    [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"], button[kind="secondary"], .stDownloadButton > button {
        background: var(--surface-l1) !important;
        border: 1px solid var(--border-input) !important;
    }
    [data-testid="stBaseButton-secondary"] *, [data-testid="stBaseButton-secondaryFormSubmit"] *, button[kind="secondary"] *, .stDownloadButton > button *,
    [data-testid="stBaseButton-secondary"] [data-testid="stMarkdownContainer"] p, [data-testid="stBaseButton-secondaryFormSubmit"] [data-testid="stMarkdownContainer"] p,
    button[kind="secondary"] [data-testid="stMarkdownContainer"] p, .stDownloadButton > button [data-testid="stMarkdownContainer"] p { color: var(--foreground) !important; }
    [data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseButton-secondaryFormSubmit"]:hover, button[kind="secondary"]:hover, .stDownloadButton > button:hover {
        background: var(--surface-muted) !important;
        border-color: var(--foreground) !important;
    }
    /* labels wrap instead of truncating; the button grows rather than hiding words */
    [data-testid^="stBaseButton"] { padding: var(--space-2) var(--space-3) !important; }
    [data-testid^="stBaseButton"] p, .stButton > button p { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; overflow-wrap: break-word; }
    /* unchecked checkbox and radio edges reach 3:1 (checked ones keep the accent) */
    [data-testid="stCheckbox"] label:not(:has(input:checked)) > div:not([data-testid]),
    [data-testid="stRadioOption"]:not(:has(input:checked)) > div > div:first-child { border-color: var(--border-input) !important; }
    /* destructive confirm (inside the confirmation dialog) */
    [class*="__danger"] button, [class*="__danger"] [data-testid^="stBaseButton"] {
        background: var(--stop) !important;
        border: 1px solid var(--stop) !important;
    }
    [class*="__danger"] button *, [class*="__danger"] [data-testid^="stBaseButton"] *,
    [class*="__danger"] button [data-testid="stMarkdownContainer"] p { color: #FFFFFF !important; }
    [class*="__danger"] button:hover { background: #A51F1F !important; border-color: #A51F1F !important; }
    /* disabled: readable label, no ghost button */
    [data-testid^="stBaseButton"]:disabled, .stButton > button:disabled {
        background: var(--surface-muted) !important;
        border: 1px solid var(--border-l1) !important;
        cursor: not-allowed !important;
        opacity: 1 !important;
    }
    [data-testid^="stBaseButton"]:disabled *, .stButton > button:disabled *,
    [data-testid^="stBaseButton"]:disabled [data-testid="stMarkdownContainer"] p { color: var(--text-3) !important; }

    /* Form controls (Streamlit 1.67 DOM). The 1px edge is an inset outline, so the control and its
       input are both exactly 44px tall; the edge reaches 3:1 so a field is visible without its label. */
    [data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"], [data-testid="stTextAreaRootElement"],
    [data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"] {
        min-height: var(--hit) !important;
        border: 0 !important;
        outline: 1px solid var(--border-input) !important;
        outline-offset: -1px !important;
        border-radius: var(--radius) !important;
        background: var(--surface-l1) !important;
        box-shadow: none !important;
    }
    [data-testid="stTextInputField"], [data-testid="stNumberInputField"], [data-testid="stSelectbox"] input[role="combobox"] {
        min-height: var(--hit) !important;
        font-size: var(--text-body) !important;
        line-height: var(--leading-body) !important;
    }
    [data-testid="stSelectbox"] button[aria-haspopup="listbox"] { min-width: var(--hit) !important; min-height: var(--hit) !important; }
    [data-testid="stTextInputRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
    [data-testid="stSelectbox"] [role="group"]:focus-within, [data-testid="stMultiSelect"] [role="group"]:focus-within {
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px !important;
    }
    [data-testid="stTextInputField"]:focus, [data-testid="stNumberInputField"]:focus, [data-testid="stSelectbox"] input[role="combobox"]:focus { outline: none !important; box-shadow: none !important; }
    [data-testid="stSlider"] [role="group"] { min-height: var(--hit); }
    [data-testid="stSlider"] input[type="range"] { min-height: var(--hit) !important; }
    /* chart and table toolbars appear on hover only; keep the glyphs, give them a 44px target */
    [data-testid="stElementToolbarButton"], button[aria-label="Fullscreen"], button[aria-label^="Scroll tabs"] { min-width: var(--hit) !important; min-height: var(--hit) !important; }
    .js-plotly-plot .modebar { display: none !important; }
    [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
        min-height: var(--hit) !important;
        border-radius: var(--radius) !important;
        border-color: var(--border-input) !important;
        background: var(--surface-l1) !important;
    }
    [data-baseweb="input"] input, [data-baseweb="select"] div[value], [data-baseweb="select"] input { font-size: var(--text-body) !important; }
    [data-baseweb="select"] input, [data-baseweb="select"] [role="combobox"] { min-height: var(--hit) !important; }
    [data-baseweb="select"] button { min-width: var(--hit) !important; min-height: var(--hit) !important; }
    [data-testid="stCheckbox"] label, [data-testid="stRadio"] label, [data-testid="stToggle"] label { min-height: var(--hit); align-items: center; }
    [data-baseweb="slider"] [role="slider"] { position: relative; }
    [data-baseweb="slider"] [role="slider"]::after { content: ""; position: absolute; inset: -14px; }
    [data-testid="stAlert"] {
        border-radius: var(--radius) !important;
        border: 1px solid var(--border-l1) !important;
        box-shadow: none !important;
    }
    [data-testid="stAlert"] p { font-size: var(--text-secondary) !important; max-width: none; }
    /* modal dialog = L3 surface */
    div[role="dialog"] {
        background: var(--surface-l1) !important;
        border: 1px solid var(--border-l1) !important;
        border-radius: var(--radius) !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.07) !important;
    }

    /* ---- Tabs: underline only (Streamlit 1.67 renders role=tab divs; older builds render baseweb buttons) ---- */
    [role="tablist"], [data-baseweb="tab-list"] {
        gap: var(--space-1) !important;
        background: transparent !important;
        border-bottom: 1px solid var(--border-l1) !important;
    }
    [data-testid="stTab"], button[data-baseweb="tab"] {
        display: flex !important;
        align-items: center !important;
        background: transparent !important;
        border-radius: 0 !important;
        min-height: var(--hit) !important;
        padding: 0 var(--space-4) !important;
        opacity: 1 !important;
        visibility: visible !important;
    }
    [data-testid="stTab"] p, button[data-baseweb="tab"] p, button[data-baseweb="tab"] span {
        font-size: var(--text-secondary) !important;
        font-weight: var(--w-medium) !important;
        line-height: var(--leading-body) !important;
        color: var(--text-2) !important;
        margin: 0 !important;
        opacity: 1 !important;
        max-width: none;
    }
    [data-testid="stTab"]:hover p, button[data-baseweb="tab"]:hover p { color: var(--foreground) !important; }
    [data-testid="stTab"][aria-selected="true"] p, button[data-baseweb="tab"][aria-selected="true"] p {
        color: var(--accent) !important;
        font-weight: var(--w-semibold) !important;
    }
    [data-testid="stTab"] > div:not([data-testid]), [data-baseweb="tab-highlight"] { background: var(--accent) !important; height: 2px !important; }
    [data-baseweb="tab-border"] { background: transparent !important; }
    /* help (?) icons: keep the 16px glyph, give it a 44px target without moving the layout */
    button[aria-label^="Help for"] { box-sizing: content-box !important; padding: 14px !important; margin: -14px !important; }

    /* ---- Native st.metric ---- */
    [data-testid="stMetricValue"] {
        font-size: var(--text-h2) !important;
        font-weight: var(--w-semibold) !important;
        line-height: var(--leading-heading) !important;
        color: var(--foreground) !important;
        font-variant-numeric: tabular-nums;
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
        font-size: var(--text-secondary) !important;
        font-weight: var(--w-medium) !important;
        color: var(--text-3) !important;
    }

    /* ==========================================================================
       COMPONENTS (rendered by components/icons.py)
       ========================================================================== */
    .executive-header {
        display: flex;
        align-items: flex-start;
        gap: var(--space-3);
        padding: 0 0 var(--space-4) 0;
        margin: 0 0 var(--space-6) 0;
        border-bottom: 1px solid var(--border-l1);
    }
    .header-icon-box { color: var(--text-3); flex-shrink: 0; display: flex; padding-top: var(--space-1); }
    .header-icon-box svg { width: 32px; height: 32px; }
    .header-title {
        font-size: var(--text-h1);
        font-weight: var(--w-semibold);
        line-height: var(--leading-display);
        color: var(--foreground);
        margin: 0;
    }
    .header-subtitle {
        font-size: var(--text-body);
        line-height: var(--leading-body);
        color: var(--text-3);
        margin-top: var(--space-2);
        max-width: var(--prose-max);
    }

    /* KPI tile: the lamp carries the status */
    .metric-card {
        background: var(--surface-l1);
        border: 1px solid var(--border-l1);
        border-radius: var(--radius);
        padding: var(--space-3) var(--space-4);
        margin-bottom: var(--space-3);
        min-height: 120px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        gap: var(--space-1);
        overflow: hidden;
    }
    .metric-label {
        display: flex;
        align-items: center;
        gap: var(--space-2);
        font-size: var(--text-secondary);
        font-weight: var(--w-medium);
        line-height: var(--leading-body);
        color: var(--text-3);
    }
    .lamp { flex: none; align-self: flex-start; margin-top: 7px; width: 8px; height: 8px; border-radius: 50%; background: var(--border-input); }
    .lamp-success { background: var(--go-fill); }
    .lamp-warning { background: var(--caution-fill); }
    .lamp-danger  { background: var(--stop-fill); }
    .lamp-primary { background: var(--accent); }
    .metric-value {
        font-size: var(--text-h3);
        font-weight: var(--w-semibold);
        line-height: var(--leading-heading);
        color: var(--foreground);
        font-variant-numeric: tabular-nums;
        overflow-wrap: break-word;
    }
    .metric-subtext {
        font-size: var(--text-meta);
        line-height: var(--leading-meta);
        color: var(--text-3);
        overflow-wrap: break-word;
    }

    /* Badges: state only. Solid = selected, pale = status. Static metadata stays plain text. */
    .badge-primary, .badge-success, .badge-warning, .badge-danger, .badge-neutral {
        display: inline-flex;
        align-items: center;
        gap: var(--space-2);
        padding: var(--space-1) var(--space-2);
        border-radius: var(--radius);
        font-size: var(--text-secondary);
        font-weight: var(--w-medium);
        line-height: 1.5;
        border: 1px solid transparent;
    }
    .badge-primary { background: var(--accent); color: #FFFFFF; border-color: var(--accent); }
    .badge-success { background: var(--go-tint); color: #0B6B3C; border-color: #BFDCCB; }
    .badge-warning { background: var(--caution-tint); color: #7A4600; border-color: #EBD39A; }
    .badge-danger  { background: var(--stop-tint); color: #9B1C1C; border-color: #EFC3BC; }
    .badge-neutral { background: var(--surface-muted); color: var(--text-2); border-color: var(--border-l1); }
    .badge-success::before, .badge-warning::before, .badge-danger::before { content: ""; width: 8px; height: 8px; border-radius: 50%; }
    .badge-success::before { background: var(--go-fill); }
    .badge-warning::before { background: var(--caution-fill); }
    .badge-danger::before  { background: var(--stop-fill); }

    /* Mission lifecycle: a real sequence, drawn as a line with stops */
    .stepper-container {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        background: var(--surface-l1);
        border: 1px solid var(--border-l1);
        border-radius: var(--radius);
        padding: var(--space-4) var(--space-6);
        margin: var(--space-4) 0 var(--space-6) 0;
    }
    .step-node { display: flex; flex-direction: column; align-items: center; text-align: center; flex: 0 0 auto; min-width: 96px; }
    .step-circle {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: var(--surface-l1);
        color: var(--text-3);
        font-size: var(--text-secondary);
        font-weight: var(--w-semibold);
        display: flex;
        align-items: center;
        justify-content: center;
        border: 2px solid var(--border-input);
        margin-bottom: var(--space-2);
        font-variant-numeric: tabular-nums;
    }
    .step-circle-active { background: var(--accent); color: #FFFFFF; border-color: var(--accent); }
    .step-circle-done   { background: var(--go); color: #FFFFFF; border-color: var(--go); }
    .step-title { font-size: var(--text-secondary); font-weight: var(--w-medium); line-height: var(--leading-body); color: var(--foreground); }
    .step-desc  { font-size: var(--text-meta); line-height: var(--leading-meta); color: var(--text-3); }

    /* Loading: a skeleton that matches the tile grid; appears only after 100ms so fast loads never flash */
    @keyframes sk-reveal { to { opacity: 1; } }
    .skeleton-row {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(176px, 1fr));
        gap: var(--space-4);
        margin-bottom: var(--space-4);
        opacity: 0;
        animation: sk-reveal var(--motion-100) var(--ease-out) 100ms forwards !important;
    }
    .skeleton-tile {
        background: var(--surface-l1);
        border: 1px solid var(--border-l1);
        border-radius: var(--radius);
        padding: var(--space-3) var(--space-4);
        min-height: 120px;
        display: flex;
        flex-direction: column;
        gap: var(--space-2);
    }
    .sk { display: block; background: var(--surface-muted); border-radius: var(--radius); }
    .sk-label { height: 12px; width: 55%; }
    .sk-value { height: 32px; width: 70%; }
    .sk-sub   { height: 12px; width: 45%; }

    /* Empty state: stays inside an L1 frame; header, value sentence, one action */
    .empty-state {
        background: var(--surface-l1);
        border: 1px solid var(--border-l1);
        border-radius: var(--radius);
        padding: var(--space-6);
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: var(--space-2);
    }
    .empty-state p.empty-title { margin: 0 !important; font-size: var(--text-h4) !important; font-weight: var(--w-semibold) !important; line-height: var(--leading-heading) !important; color: var(--foreground) !important; }
    .empty-state p.empty-body { margin: 0 !important; font-size: var(--text-secondary) !important; line-height: var(--leading-body) !important; color: var(--text-2) !important; max-width: var(--prose-max); }
    .empty-state .empty-cta, .empty-state .empty-cta:visited {
        display: inline-flex;
        align-items: center;
        min-height: var(--hit);
        margin-top: var(--space-2);
        padding: 0 var(--space-4);
        background: var(--accent);
        color: #FFFFFF !important;
        border-radius: var(--radius);
        font-size: var(--text-secondary);
        font-weight: var(--w-medium);
        text-decoration: none;
    }
    .empty-state .empty-cta:hover { background: var(--accent-hover); }

    /* Inline field error: same slot as helper text, announced to assistive tech */
    p.field-error, [data-testid="stMarkdownContainer"] p.field-error {
        margin: var(--space-1) 0 0 0 !important;
        font-size: var(--text-secondary) !important;
        line-height: var(--leading-body) !important;
        color: var(--stop) !important;
        font-weight: var(--w-medium) !important;
    }

    /* Static metadata stays plain text, not a pill */
    .meta-text { font-size: var(--text-secondary); font-weight: var(--w-medium); line-height: 1.5; color: var(--text-2); }

    /* Signal network helpers (pages/4_Signal_Network.py) */
    .signal-telemetry-card { border-radius: var(--radius) !important; }
    .protocol-arrow { color: var(--text-3); }

    /* ==========================================================================
       VIEWPORTS: narrow < 768, medium 768+, wide cap 1280 (main page only)
       ========================================================================== */
    @media (min-width: 768px) {
        [data-testid="stHorizontalBlock"] { row-gap: var(--space-4) !important; }
        [data-testid="stColumn"] { min-width: 136px !important; }
        .safe-phase-protocol-grid { grid-template-columns: 1fr auto 1fr auto 1fr auto 1fr auto 1fr !important; }
        .signal-telemetry-card { min-height: 248px !important; }
    }
    @media (max-width: 767.98px) {
        /* Streamlit's own header carries the menu button that opens the same sidebar */
        [data-testid="stHeader"] {
            display: flex !important;
            background: var(--surface-l1) !important;
            border-bottom: 1px solid var(--border-l1) !important;
            height: 48px !important;
        }
        [data-testid="stToolbar"] { display: flex !important; }
        [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display: none !important; }
        [data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] button { min-width: var(--hit) !important; min-height: var(--hit) !important; }
        [data-testid="stMainBlockContainer"] { padding: 64px var(--space-4) var(--space-8) var(--space-4) !important; }
        div[data-testid="stHorizontalBlock"] { flex-direction: column !important; gap: var(--space-3) !important; }
        div[data-testid="stColumn"], div[data-testid="column"] { width: 100% !important; min-width: 100% !important; flex: 1 1 100% !important; }
        .executive-header { gap: var(--space-2); }
        .header-icon-box svg { width: 24px; height: 24px; }
        .header-title { font-size: var(--text-h3); line-height: var(--leading-heading); }
        .header-subtitle { font-size: var(--text-secondary); }
        [data-testid^="stBaseButton"], .stButton > button { width: 100% !important; }
        [role="tablist"], [data-baseweb="tab-list"] { overflow-x: auto !important; flex-wrap: nowrap !important; scrollbar-width: none !important; }
        [role="tablist"]::-webkit-scrollbar, [data-baseweb="tab-list"]::-webkit-scrollbar { display: none !important; }
        [data-testid="stTab"], button[data-baseweb="tab"] { white-space: nowrap !important; padding: 0 var(--space-3) !important; }
        .stepper-container { overflow-x: auto !important; justify-content: flex-start !important; gap: var(--space-2) !important; padding: var(--space-4) var(--space-3) !important; }
        .step-node { min-width: 96px !important; }
        .metric-card { min-height: 104px !important; }
        .metric-value { font-size: var(--text-h3) !important; }
        .safe-phase-protocol-grid { grid-template-columns: 1fr !important; gap: var(--space-2) !important; }
        .protocol-arrow { transform: rotate(90deg) !important; margin: var(--space-1) auto !important; text-align: center !important; }
        .signal-telemetry-card { height: auto !important; min-height: unset !important; max-height: none !important; margin-bottom: var(--space-3) !important; }
        img, iframe, svg, div.stPlotlyChart { max-width: 100% !important; box-sizing: border-box !important; }
    }
</style>
"""


def render_sidebar_badge() -> str:
    """Kept for page imports. The sidebar masthead is drawn by the theme CSS."""
    return ""


def render_header(title: str, subtitle: str, svg_icon: str) -> str:
    return f"""
    <div class="executive-header">
        <div class="header-icon-box">{svg_icon}</div>
        <div>
            <div class="header-title">{title}</div>
            <div class="header-subtitle">{subtitle}</div>
        </div>
    </div>
    """


_LAMP = {
    "primary": "lamp-primary",
    "success": "lamp-success",
    "warning": "lamp-warning",
    "danger": "lamp-danger",
}


def render_metric_card(label: str, value: str, subtext: str = "", status: str = "neutral") -> str:
    lamp = _LAMP.get(status, "")
    sub = f'<div class="metric-subtext">{subtext}</div>' if subtext else ""
    return f"""
    <div class="metric-card">
        <div class="metric-label"><span class="lamp {lamp}"></span>{label}</div>
        <div class="metric-value">{value}</div>
        {sub}
    </div>
    """


def render_stepper(current_step: int = 1) -> str:
    steps = [
        ("Dispatch", "108 call received"),
        ("Base route", "Initial Dijkstra"),
        ("Congestion", "YOLOv8 detection"),
        ("Re-route", "Hysteresis delta"),
        ("Preemption", "ESP32 safe phase"),
        ("Trauma bay", "Patient handover"),
    ]
    html = '<div class="stepper-container">'
    for idx, (title, desc) in enumerate(steps, 1):
        if idx < current_step:
            circle_cls = "step-circle step-circle-done"
            symbol = "&#10003;"
        elif idx == current_step:
            circle_cls = "step-circle step-circle-active"
            symbol = str(idx)
        else:
            circle_cls = "step-circle"
            symbol = str(idx)

        html += f"""
        <div class="step-node">
            <div class="{circle_cls}">{symbol}</div>
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
        </div>
        """
        if idx < len(steps):
            line_color = "#0E7C47" if idx < current_step else ("#0B5B3A" if idx == current_step else "#DCE2DD")
            html += f'<div style="flex:1; min-width:12px; height:4px; background:{line_color}; margin:12px 4px 0 4px;"></div>'

    html += "</div>"
    return html


def render_skeleton(tiles: int = 5, caption: str = "Loading live data", height: int = 120) -> str:
    """Tile-shaped placeholder for a KPI strip. Appears after 100 ms, so fast loads never flash it."""
    tile = (
        f'<div class="skeleton-tile" style="min-height:{height}px;">'
        '<span class="sk sk-label"></span><span class="sk sk-value"></span><span class="sk sk-sub"></span>'
        "</div>"
    )
    return f'<div class="skeleton-row" role="status" aria-busy="true" aria-label="{caption}">{tile * tiles}</div>'


def render_empty_state(title: str, body: str, cta_label: str = "", cta_href: str = "") -> str:
    """Empty state: what belongs here, why it matters, and one action. Sits inside an L1 frame."""
    cta = f'<a class="empty-cta" href="{cta_href}" target="_self">{cta_label}</a>' if cta_label and cta_href else ""
    return (
        f'<section class="empty-state" aria-label="{title}">'
        f'<p class="empty-title">{title}</p><p class="empty-body">{body}</p>{cta}'
        "</section>"
    )


def render_field_error(message: str) -> str:
    """Inline error for a form field. Blameless, leads with the fix."""
    return f'<p class="field-error" role="alert">{message}</p>'


def render_traffic_light_widget(active_color: str = "GREEN") -> str:
    off = "#34493E"
    red_fill = "#D93A2B" if active_color == "RED" else off
    yellow_fill = "#F2A900" if active_color == "YELLOW" else off
    green_fill = "#1A9A5B" if active_color == "GREEN" else off
    glow_red = '<circle cx="22" cy="22" r="12" fill="#D93A2B" opacity="0.3"/>' if active_color == "RED" else ""
    glow_yellow = '<circle cx="22" cy="52" r="12" fill="#F2A900" opacity="0.3"/>' if active_color == "YELLOW" else ""
    glow_green = '<circle cx="22" cy="82" r="12" fill="#1A9A5B" opacity="0.3"/>' if active_color == "GREEN" else ""
    return f"""<svg width="44" height="104" viewBox="0 0 44 104" fill="none" xmlns="http://www.w3.org/2000/svg" style="display:inline-block;">
        <rect width="44" height="104" rx="8" fill="#14281F" stroke="#34493E" stroke-width="2"/>
        {glow_red}
        <circle cx="22" cy="22" r="9" fill="{red_fill}"/>
        {glow_yellow}
        <circle cx="22" cy="52" r="9" fill="{yellow_fill}"/>
        {glow_green}
        <circle cx="22" cy="82" r="9" fill="{green_fill}"/>
    </svg>"""
