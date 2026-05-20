%%writefile app.py
import streamlit as st
import json
import os
from groq import Groq

# =========================================
# CONFIGURACIÓN STREAMLIT
# =========================================

st.set_page_config(
    page_title="BetVision",
    page_icon="🔥",
    layout="wide"
)

# =========================================
# CSS GLOBAL — TEMA CASINO OSCURO
# =========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@300;400;600;700&display=swap');
:root {
    --gold:#FFD700; --gold-dim:#B8960C; --purple:#7B2FBE; --purple-light:#A855F7;
    --bg:#0A0A0F; --bg2:#0F0F1A; --bg3:#141426; --card:#12121E;
    --card-border:rgba(255,215,0,0.12); --text:#E8E8F0; --text-dim:#7A7A9A;
}
html, body, [data-testid="stApp"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Rajdhani', sans-serif !important;
}
[data-testid="stApp"] {
    background:
        radial-gradient(ellipse at 10% 20%, rgba(123,47,190,0.08) 0%, transparent 50%),
        radial-gradient(ellipse at 90% 80%, rgba(255,215,0,0.04) 0%, transparent 50%),
        var(--bg) !important;
}
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }
.block-container { padding-top: 1.5rem !important; max-width: 900px !important; }
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg2); }
::-webkit-scrollbar-thumb { background: var(--gold-dim); border-radius: 2px; }

/* HEADER */
.bv-header { text-align: center; padding: 1.2rem 0 0.5rem; }
.bv-logo {
    font-family: 'Orbitron', monospace; font-size: 2.8rem; font-weight: 900;
    background: linear-gradient(135deg, #FFD700 0%, #A855F7 50%, #FFD700 100%);
    background-size: 200% auto; -webkit-background-clip: text;
    -webkit-text-fill-color: transparent; background-clip: text;
    animation: shimmer 4s linear infinite; letter-spacing: 0.15em;
}
.bv-tagline { font-size: 0.75rem; color: var(--text-dim); letter-spacing: 0.3em; text-transform: uppercase; }
@keyframes shimmer { 0% { background-position: 0% center; } 100% { background-position: 200% center; } }
.bv-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--gold-dim), var(--purple), var(--gold-dim), transparent);
    margin: 0.8rem 0; opacity: 0.6;
}

/* BADGES */
.badge { display:inline-block; padding:2px 10px; border-radius:20px; font-size:0.68rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; margin-right:6px; margin-bottom:8px; }
.badge-activo   { background:rgba(0,230,118,0.12); color:#00E676; border:1px solid rgba(0,230,118,0.3); }
.badge-deporte  { background:rgba(0,100,255,0.15); color:#60A5FA; border:1px solid rgba(96,165,250,0.3); }
.badge-cripto   { background:rgba(255,140,0,0.15); color:#FB923C; border:1px solid rgba(251,146,60,0.3); }
.badge-politica { background:rgba(255,50,50,0.15); color:#F87171; border:1px solid rgba(248,113,113,0.3); }
.badge-tecnologia { background:rgba(123,47,190,0.2); color:#C084FC; border:1px solid rgba(192,132,252,0.3); }
.badge-cultura  { background:rgba(236,72,153,0.15); color:#F472B6; border:1px solid rgba(244,114,182,0.3); }
.badge-general  { background:rgba(255,215,0,0.1); color:var(--gold); border:1px solid rgba(255,215,0,0.25); }

/* TARJETA EVENTO */
.event-card {
    background: var(--card); border: 1px solid var(--card-border);
    border-radius: 16px; padding: 1.5rem; margin-bottom: 1rem;
    position: relative; overflow: hidden;
    box-shadow: 0 4px 30px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,215,0,0.06);
}
.event-card::before {
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, transparent, var(--purple-light), var(--gold), var(--purple-light), transparent);
    opacity: 0.5;
}
.event-title { font-family:'Rajdhani',sans-serif; font-size:1.35rem; font-weight:700; color:#F0F0FF; line-height:1.3; margin:0.4rem 0 0.6rem; }
.event-context { font-size:0.88rem; color:var(--text-dim); line-height:1.5; margin-bottom:1rem; }
.creador-tag { font-size:0.72rem; color:var(--gold-dim); margin-bottom:0.3rem; }
.noticia-link { display:inline-flex; align-items:center; gap:4px; font-size:0.75rem; color:var(--purple-light); text-decoration:none; border-bottom:1px solid rgba(168,85,247,0.3); padding-bottom:1px; margin-bottom:0.8rem; }

/* POZO */
.pozo-display { text-align:center; padding:0.8rem 1rem; background:linear-gradient(135deg,rgba(255,215,0,0.05),rgba(123,47,190,0.08)); border:1px solid rgba(255,215,0,0.15); border-radius:12px; margin-bottom:1rem; }
.pozo-label { font-size:0.65rem; letter-spacing:0.25em; text-transform:uppercase; color:var(--text-dim); margin-bottom:2px; }
.pozo-amount { font-family:'Orbitron',monospace; font-size:1.6rem; font-weight:700; color:var(--gold); text-shadow:0 0 20px rgba(255,215,0,0.3); }
.pozo-sub { font-size:0.7rem; color:var(--text-dim); margin-top:2px; }

/* STATS */
.stats-row { display:flex; gap:8px; margin-bottom:1rem; }
.stat-chip { flex:1; background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.06); border-radius:8px; padding:6px 8px; text-align:center; }
.stat-chip .val { font-family:'Orbitron',monospace; font-size:0.9rem; color:var(--gold); font-weight:700; }
.stat-chip .lbl { font-size:0.6rem; color:var(--text-dim); text-transform:uppercase; letter-spacing:0.1em; }

/* ODDS */
.odds-wrap { margin:0.8rem 0; }
.odds-label { display:flex; justify-content:space-between; font-size:0.75rem; color:var(--text-dim); margin-bottom:4px; }
.odds-bar { display:flex; height:32px; border-radius:8px; overflow:hidden; box-shadow:0 2px 12px rgba(0,0,0,0.4); }
.odds-si { background:linear-gradient(90deg,#00C853,#00E676); display:flex; align-items:center; justify-content:center; font-weight:700; font-size:0.85rem; color:#001a08; }
.odds-no { background:linear-gradient(90deg,#FF3D57,#FF6B6B); display:flex; align-items:center; justify-content:center; font-weight:700; font-size:0.85rem; color:#1a0005; }

/* BOTONES */
.stButton > button {
    font-family: 'Rajdhani', sans-serif !important; font-weight: 700 !important;
    letter-spacing: 0.08em !important; border-radius: 10px !important;
    transition: all 0.2s !important; font-size: 0.95rem !important;
    background: linear-gradient(135deg, rgba(255,215,0,0.1), rgba(123,47,190,0.15)) !important;
    color: var(--gold) !important; border: 1px solid rgba(255,215,0,0.25) !important;
}

/* INPUTS */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: var(--bg3) !important; border: 1px solid rgba(255,215,0,0.15) !important;
    border-radius: 8px !important; color: var(--text) !important;
    font-family: 'Rajdhani', sans-serif !important;
}

/* SIDEBAR */
[data-testid="stSidebar"] { background: var(--bg2) !important; border-right: 1px solid rgba(255,215,0,0.08) !important; }

/* PERFIL */
.profile-card { background:linear-gradient(135deg,rgba(255,215,0,0.06),rgba(123,47,190,0.1)); border:1px solid rgba(255,215,0,0.15); border-radius:14px; padding:1.2rem; margin-bottom:1rem; text-align:center; }
.profile-avatar { width:52px; height:52px; background:linear-gradient(135deg,var(--gold-dim),var(--purple)); border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:1.4rem; margin:0 auto 0.6rem; border:2px solid rgba(255,215,0,0.3); }
.profile-name { font-family:'Orbitron',monospace; font-size:0.85rem; color:var(--gold); letter-spacing:0.1em; font-weight:700; }
.profile-saldo { font-family:'Orbitron',monospace; font-size:1.4rem; font-weight:900; color:#fff; margin:0.3rem 0 0.1rem; }
.profile-saldo-label { font-size:0.62rem; color:var(--text-dim); letter-spacing:0.2em; text-transform:uppercase; }

/* NIVEL */
.nivel-wrap { margin:0.8rem 0; }
.nivel-header { display:flex; justify-content:space-between; font-size:0.72rem; color:var(--text-dim); margin-bottom:4px; }
.nivel-bar-bg { background:rgba(255,255,255,0.05); border-radius:4px; height:6px; overflow:hidden; }
.nivel-bar-fill { height:100%; border-radius:4px; background:linear-gradient(90deg,var(--purple),var(--gold)); }

/* RANKING */
.rank-item { display:flex; align-items:center; gap:8px; padding:6px 0; border-bottom:1px solid rgba(255,255,255,0.04); font-size:0.82rem; }
.rank-pos { font-family:'Orbitron',monospace; font-size:0.7rem; color:var(--text-dim); width:18px; text-align:center; }
.rank-pos-1 { color:var(--gold); }
.rank-name { flex:1; color:var(--text); }
.rank-amount { color:var(--gold); font-weight:600; font-size:0.75rem; }

/* HISTORIAL */
.hist-item { background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.05); border-radius:8px; padding:0.6rem 0.8rem; margin-bottom:0.5rem; font-size:0.8rem; }
.hist-item .evento { color:var(--text); font-weight:600; margin-bottom:2px; }
.hist-item .detalle { color:var(--text-dim); font-size:0.72rem; }

/* PANEL ADMIN */
.admin-panel { background:linear-gradient(135deg,rgba(123,47,190,0.08),rgba(255,215,0,0.04)); border:1px solid rgba(168,85,247,0.2); border-radius:14px; padding:1.2rem; margin:1rem 0; }
.admin-title { font-family:'Orbitron',monospace; font-size:0.75rem; color:var(--purple-light); letter-spacing:0.2em; text-transform:uppercase; margin-bottom:0.8rem; }

/* MISC */
.section-title { font-family:'Orbitron',monospace; font-size:0.7rem; color:var(--text-dim); letter-spacing:0.25em; text-transform:uppercase; margin:1.2rem 0 0.6rem; }
.event-counter { text-align:center; font-size:0.68rem; color:var(--text-dim); letter-spacing:0.15em; text-transform:uppercase; margin-bottom:0.2rem; }
.dots-nav { display:flex; justify-content:center; align-items:center; gap:6px; padding:0.8rem 0; }
.dot { width:8px; height:8px; border-radius:50%; background:rgba(255,255,255,0.1); border:1px solid rgba(255,215,0,0.2); }
.dot-active { background:var(--gold); box-shadow:0 0 8px rgba(255,215,0,0.6); width:24px; border-radius:4px; }
.stRadio > div > label { background:rgba(255,255,255,0.03) !important; border:1px solid rgba(255,215,0,0.1) !important; border-radius:8px !important; padding:0.4rem 0.8rem !important; color:var(--text) !important; }
/* ── LIVE CHAT ───────────────────────────────────── */
.livechat-wrap {
    width: 100%;
    margin: 0.6rem 0 0.2rem;
}
.livechat-label {
    font-size: 0.62rem;
    color: var(--text-dim);
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    gap: 6px;
}
.livechat-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #00E676;
    box-shadow: 0 0 6px rgba(0,230,118,0.8);
    animation: pulse-dot 1.4s ease-in-out infinite;
}
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.4; transform: scale(0.7); }
}
.livechat-feed {
    display: flex;
    flex-direction: column;
    gap: 5px;
    max-height: 200px;
    overflow-y: auto;
    overflow-x: hidden;
    scroll-behavior: smooth;
    padding-right: 4px;
}
.livechat-feed::-webkit-scrollbar {
    width: 3px;
}
.livechat-feed::-webkit-scrollbar-track {
    background: transparent;
}
.livechat-feed::-webkit-scrollbar-thumb {
    background: rgba(123,47,190,0.4);
    border-radius: 2px;
}
.chat-msg {
    display: inline-flex;
    align-items: flex-start;
    gap: 6px;
    padding: 5px 10px;
    border-radius: 10px;
    font-size: 0.76rem;
    line-height: 1.35;
    max-width: 100%;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    animation: slideUp 0.35s ease-out;
    border: 1px solid transparent;
    width: fit-content;
}
@keyframes slideUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
.msg-sistema {
    background: rgba(255,215,0,0.07);
    border-color: rgba(255,215,0,0.15);
    color: #C8A800;
}
.msg-sistema .msg-icon { color: #FFD700; font-size: 0.8rem; }
.msg-ia {
    background: rgba(123,47,190,0.12);
    border-color: rgba(168,85,247,0.2);
    color: #C084FC;
}
.msg-ia .msg-icon { font-size: 0.8rem; }
.msg-usuario {
    background: rgba(255,255,255,0.04);
    border-color: rgba(255,255,255,0.07);
    color: #A0A0B8;
}
.msg-nombre {
    color: #7B8CDE;
    font-weight: 700;
    font-size: 0.7rem;
    white-space: nowrap;
}
</style>
""", unsafe_allow_html=True)

# =========================================
# CONFIGURACIÓN GROQ
# =========================================

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

def get_groq_client():
    return Groq(api_key=GROQ_API_KEY)

# ── FRASES IA POR CATEGORÍA ──────────────────────────
import random
import datetime

_FRASES_IA = {
    "Deportes": [
        "uy le están metiendo mucha plata a ese equipo parce 👀",
        "el SÍ tá ganando pero eso puede voltear como pantalla de bus 😭",
        "esa hinchada apostando con el corazón, no con la cabeza jaja",
        "parcero ese marcador tá más incierto que examen sin estudiar 💀",
        "hay gente entrando duro al No, saben algo que nosotros no? 👀",
        "ese pozo se calentó más rápido que arepa en tiesto 🔥",
    ],
    "Criptomonedas": [
        "ese crypto tá más volátil que novio celoso 😭",
        "jmm el mercado indeciso como colombiano en buffet 💀",
        "los que apostaron al Sí rezando duro ahorita jajaja",
        "uy ese Bitcoin haciendo de las suyas otra vez 📉",
        "hay holders apostando al No, eso es sospechoso parcero 👀",
        "el pozo subiendo más rápido que las criptos en bull run 🚀",
    ],
    "Política": [
        "el No tá quieto como candidato en debate 💀",
        "uy hay gente apostando duro al Sí, tienen info? 👀",
        "ese mercado político más enredao que Colombia misma jaja",
        "parcero la gente le cree demasiado a las encuestas 😭",
        "jmm eso puede voltear más fácil que gobierno colombiano 🤣",
        "el chat anda confiado hoy, vamos a ver pues 👀",
    ],
    "Tecnología": [
        "Apple haciendo suspenso otra vez como siempre jaja 📱",
        "la gente apostando al Sí más fe que en San Judas 😭",
        "uy ese mercado tech indeciso parcero 👀",
        "jmm los de No saben algo, tá raro eso 🤔",
        "el pozo de tech siempre el más caliente del chat 🔥",
        "apostando a la tecnología como si fuera lotería jaja",
    ],
    "Cultura": [
        "uy la gente apostando al favorito sin pensarlo jajaja 😭",
        "ese evento cultural más impredecible que novela colombiana 💀",
        "jmm el chat confiado hoy, ojalá no salga la sorpresa 👀",
        "parcero nadie sabe nada y todos apuestan, clásico 🤣",
        "el No entrando callado callado... sospechoso 👀",
        "ese pozo creciendo bonito como finca en mayo 🌿",
    ],
    "General": [
        "uy le tienen demasiada fe al Sí parcero 👀",
        "ese mercado se calentó JAJA",
        "hay gente entrando duro al No 😭",
        "uy papi esa apuesta estuvo agresiva",
        "el chat anda confiado hoy 👀",
        "jmm eso puede voltear fácil 💀",
        "ese pozo subiendo bonito parcero 🔥",
        "la gente apostando con el corazón jaja 😭",
    ]
}

_RESPUESTAS_SI = [
    "al SÍ? valiente parcero 🫡",
    "confiado en el Sí, a ver si les sale jaja 👀",
    "uy apostando al Sí duro, fe ciega 😭",
    "al Sí? ojalá no salga el No sorpresa 💀",
    "le entró al Sí sin dudar, respeto 🔥",
]

_RESPUESTAS_NO = [
    "al No? interesante movida parcero 🤔",
    "uy contracorriente apostando al No, arriesgado 👀",
    "al No? si gana ese sí está sabroso 🔥",
    "la contraria parcero, jugando diferente 😏",
    "al No entrando callado callado... 👀",
]

def _hora_corta():
    return datetime.datetime.now().strftime("%H:%M")

def groq_comentario_ia(titulo_evento, categoria, contexto_chat):
    try:
        client = get_groq_client()
        prompt = f"""Eres un comentarista colombiano pilas y chistoso de una plataforma de apuestas llamada BetVision.
Evento actual: "{titulo_evento}" (categoría: {categoria})
Actividad reciente del chat: {contexto_chat}
Tu tarea: escribe UN solo comentario corto (máximo 12 palabras) sobre lo que está pasando en las apuestas.
Usa jerga colombiana suave: parcero, uy, jmm, papi, parce, duro, bacano, etc.
Puedes usar 1 emoji máximo.
NO uses signos de exclamación exagerados.
NO repitas frases del contexto.
Responde SOLO el comentario, sin comillas ni explicaciones."""
        r = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=40
        )
        texto = r.choices[0].message.content.strip().strip('"\'')
        return texto[:80]
    except:
        categoria_key = categoria if categoria in _FRASES_IA else "General"
        return random.choice(_FRASES_IA[categoria_key])

def agregar_mensaje_chat(eventos_actuales, titulo_evento, tipo, autor, texto):
    for ev in eventos_actuales:
        if ev["titulo"] == titulo_evento:
            if "chat" not in ev:
                ev["chat"] = []
            ev["chat"].append({
                "tipo":  tipo,
                "autor": autor,
                "texto": texto,
                "hora":  _hora_corta()
            })
            if len(ev["chat"]) > 25:
                ev["chat"] = ev["chat"][-25:]
            break
    guardar_eventos(eventos_actuales)

def debe_intervenir_ia(chat_msgs):
    if len(chat_msgs) < 3:
        return False
    msgs_recientes = chat_msgs[-3:]
    ia_reciente = any(m["tipo"] == "ia" for m in msgs_recientes)
    if ia_reciente:
        return False
    desde_ultima_ia = 0
    for m in reversed(chat_msgs):
        if m["tipo"] == "ia":
            break
        desde_ultima_ia += 1
    umbral = random.randint(4, 6)
    return desde_ultima_ia >= umbral

def render_live_chat(evento_data, eventos_actuales, usuario_actual):
    titulo    = evento_data["titulo"]
    categoria = evento_data.get("categoria", "General")
    chat_msgs = evento_data.get("chat", [])

    st.markdown("""
    <div class="livechat-wrap">
        <div class="livechat-label">
            <div class="livechat-dot"></div>
            En vivo · Chat del evento
        </div>
    </div>
    """, unsafe_allow_html=True)

    if chat_msgs:
        ultimos   = chat_msgs[-6:]
        feed_html = '<div class="livechat-feed">'
        for msg in ultimos:
            hora  = msg.get("hora", "")
            texto = msg["texto"]
            tipo  = msg["tipo"]
            if tipo == "sistema":
                feed_html += f'<div class="chat-msg msg-sistema"><span class="msg-icon">🔥</span><span>{texto}</span><span style="font-size:0.62rem;color:rgba(200,168,0,0.4);margin-left:auto;padding-left:8px">{hora}</span></div>'
            elif tipo == "ia":
                feed_html += f'<div class="chat-msg msg-ia"><span class="msg-icon">🤖</span><span>{texto}</span><span style="font-size:0.62rem;color:rgba(192,132,252,0.4);margin-left:auto;padding-left:8px">{hora}</span></div>'
            elif tipo == "usuario":
                autor = msg.get("autor", "?")
                feed_html += f'<div class="chat-msg msg-usuario"><span class="msg-nombre">{autor[:12]}</span><span>{texto}</span><span style="font-size:0.62rem;color:rgba(160,160,184,0.3);margin-left:auto;padding-left:8px">{hora}</span></div>'
        feed_html += '</div>'
        st.markdown(feed_html, unsafe_allow_html=True)
    else:
        st.markdown('<div style="font-size:0.72rem;color:#3a3a5a;font-style:italic;padding:4px 0 6px">Sé el primero en apostar y activar el chat 👀</div>', unsafe_allow_html=True)

    col_input, col_send = st.columns([4, 1])
    with col_input:
        mini_msg = st.text_input("", placeholder="Manda un mini mensaje...",
                                 key=f"mini_msg_{titulo}",
                                 label_visibility="collapsed", max_chars=60)
    with col_send:
        if st.button("➤", key=f"send_msg_{titulo}", use_container_width=True):
            if mini_msg.strip():
                agregar_mensaje_chat(eventos_actuales, titulo, "usuario", usuario_actual, mini_msg.strip())
                eventos_frescos = cargar_eventos()
                ev_actual = next((e for e in eventos_frescos if e["titulo"] == titulo), None)
                if ev_actual and debe_intervenir_ia(ev_actual.get("chat", [])):
                    contexto   = " | ".join(m["texto"] for m in ev_actual["chat"][-4:] if m["tipo"] != "ia")
                    comentario = groq_comentario_ia(titulo, categoria, contexto)
                    agregar_mensaje_chat(eventos_frescos, titulo, "ia", "BetVision IA", comentario)
                st.rerun()

    st.markdown("---")

# =========================================
# FORMATO DE MILES (pesos colombianos)
# =========================================

def fmt(valor):
    return f"${valor:,.0f}".replace(",", ".")

# =========================================
# JSON USUARIOS / EVENTOS
# =========================================

ARCHIVO_USUARIOS = "usuarios.json"
ARCHIVO_EVENTOS  = "eventos.json"

def cargar_usuarios():
    try:
        with open(ARCHIVO_USUARIOS, "r") as archivo:
            return json.load(archivo)
    except:
        return {}

def guardar_usuarios(usuarios):
    with open(ARCHIVO_USUARIOS, "w") as archivo:
        json.dump(usuarios, archivo, indent=4)

def cargar_eventos():
    try:
        with open(ARCHIVO_EVENTOS, "r") as archivo:
            return json.load(archivo)
    except:
        return []

def guardar_eventos(eventos):
    with open(ARCHIVO_EVENTOS, "w") as archivo:
        json.dump(eventos, archivo, indent=4)

# =========================================
# BADGE CATEGORÍA
# =========================================

CATEGORIA_CLASE = {
    "Deportes":      "badge-deporte",
    "Criptomonedas": "badge-cripto",
    "Política":      "badge-politica",
    "Tecnología":    "badge-tecnologia",
    "Cultura":       "badge-cultura",
    "General":       "badge-general",
}

def badge_html(categoria):
    cls = CATEGORIA_CLASE.get(categoria, "badge-general")
    return f'<span class="badge {cls}">{categoria}</span>'

# =========================================
# NIVEL USUARIO
# =========================================

def get_nivel(apostado):
    if apostado >= 500000:
        return "Leyenda",  500000, 500000, 1.0
    elif apostado >= 200000:
        return "Experto",  200000, 500000, (apostado - 200000) / 300000
    elif apostado >= 50000:
        return "Apostador", 50000, 200000, (apostado - 50000) / 150000
    else:
        return "Novato", 0, 50000, apostado / 50000

# =========================================
# FUNCIÓN: GENERAR EVENTOS CON GROQ
# =========================================

def generar_eventos_groq(cantidad=10):
    try:
        client = get_groq_client()

        prompt = f"""Eres un asistente para una plataforma de apuestas tipo Polymarket.
Genera exactamente {cantidad} eventos de apuesta basados en noticias reales y tendencias actuales del mundo.
Distribúyelos en: Deportes, Criptomonedas, Política, Tecnología, Cultura.
Responde ÚNICAMENTE con JSON válido, sin texto adicional.
Formato:
[
  {{
    "titulo": "¿Pregunta de sí o no?",
    "noticia": "Contexto breve de máximo 2 oraciones.",
    "categoria": "Deportes",
    "link": "https://url-relacionada.com"
  }}
]
Genera los {cantidad} eventos ahora."""

        r = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        texto = r.choices[0].message.content.strip()
        if "```" in texto:
            texto = texto.split("```")[1]
            if texto.startswith("json"):
                texto = texto[4:]

        eventos_raw    = json.loads(texto)
        eventos_nuevos = []

        for e in eventos_raw:
            nuevo           = Evento(
                titulo=e.get("titulo", "Evento sin título"),
                noticia=e.get("noticia", ""),
                creador=None
            )
            nuevo.categoria = e.get("categoria", "General")
            nuevo.link      = e.get("link", "")
            eventos_nuevos.append(nuevo.a_dict())

        return eventos_nuevos, None

    except Exception as error:
        return [], str(error)

# =========================================
# FUNCIÓN: GROQ DECIDE EL GANADOR
# =========================================

def groq_decide_ganador(titulo, noticia):
    try:
        client = get_groq_client()

        prompt = f"""Eres un árbitro de apuestas. Decide si la respuesta es Sí o No.
Pregunta: {titulo}
Contexto: {noticia}
Instrucciones:
- Usa tu conocimiento para decidir el resultado más probable.
- Si no tienes certeza, decide basándote en tendencias y contexto.
- SIEMPRE debes dar una respuesta.
Responde ÚNICAMENTE con este JSON:
{{"resultado": "Sí", "justificacion": "Máximo 2 oraciones."}}
El resultado debe ser exactamente "Sí" o "No"."""

        r = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )

        texto = r.choices[0].message.content.strip()
        if "```" in texto:
            texto = texto.split("```")[1]
            if texto.startswith("json"):
                texto = texto[4:]

        data          = json.loads(texto)
        resultado     = data.get("resultado", "No")
        justificacion = data.get("justificacion", "La IA no pudo justificar.")

        if resultado not in ["Sí", "No"]:
            resultado = "No"

        return resultado, justificacion, None

    except Exception as error:
        return "No", "No se pudo obtener respuesta de la IA.", str(error)

# =========================================
# FUNCIÓN: AUTOCOMPLETE A 10 EVENTOS
# =========================================

def autocomplete_eventos():
    eventos   = cargar_eventos()
    activos   = [e for e in eventos if e["activo"]]
    faltantes = 10 - len(activos)

    if faltantes > 0 and GROQ_API_KEY:
        nuevos, _ = generar_eventos_groq(cantidad=faltantes)
        if nuevos:
            eventos.extend(nuevos)
            guardar_eventos(eventos)

# =========================================
# FUNCIÓN: CERRAR EVENTO Y REPARTIR POZO
# =========================================

def cerrar_evento(evento_obj, ganador, justificacion, eventos_actuales, cerrador):
    usuarios_temp = cargar_usuarios()

    apuestas_ganadoras  = evento_obj.apuestas_si if ganador == "Sí" else evento_obj.apuestas_no
    apuestas_perdedoras = evento_obj.apuestas_no if ganador == "Sí" else evento_obj.apuestas_si

    monto_total_ganadores = sum(a["monto"] for a in apuestas_ganadoras)

    comision  = int(evento_obj.total_pozo * 0.08)
    pozo_neto = evento_obj.total_pozo - comision

    # Comisión al premium que cierra
    if cerrador in usuarios_temp:
        usuarios_temp[cerrador]["saldo"] += comision

    # Si nadie apostó al lado ganador → devolver dinero
    if monto_total_ganadores == 0:
        for apuesta in apuestas_perdedoras:
            nombre = apuesta["usuario"]
            usuarios_temp[nombre]["saldo"] += apuesta["monto"]
            for h in usuarios_temp[nombre]["historial"]:
                if h["evento"] == evento_obj.titulo:
                    h["resultado"] = "↩️ Devuelto"

        guardar_usuarios(usuarios_temp)

        for ev in eventos_actuales:
            if ev["titulo"] == evento_obj.titulo:
                ev["activo"] = False
                break

        guardar_eventos(eventos_actuales)
        autocomplete_eventos()
        return comision, pozo_neto, True

    # Repartir proporcionalmente
    for apuesta in apuestas_ganadoras:
        nombre         = apuesta["usuario"]
        monto_apostado = apuesta["monto"]
        proporcion     = monto_apostado / monto_total_ganadores
        ganancia       = int(pozo_neto * proporcion)

        usuarios_temp[nombre]["saldo"] += ganancia

        for h in usuarios_temp[nombre]["historial"]:
            if h["evento"] == evento_obj.titulo:
                h["resultado"] = f"🏆 Ganó +{fmt(ganancia)}"

    for apuesta in apuestas_perdedoras:
        nombre = apuesta["usuario"]
        for h in usuarios_temp[nombre]["historial"]:
            if h["evento"] == evento_obj.titulo:
                h["resultado"] = "❌ Perdió"

    guardar_usuarios(usuarios_temp)

    for ev in eventos_actuales:
        if ev["titulo"] == evento_obj.titulo:
            ev["activo"]        = False
            ev["resultado_ia"]  = ganador
            ev["justificacion"] = justificacion
            break

    guardar_eventos(eventos_actuales)
    autocomplete_eventos()
    return comision, pozo_neto, False

# =========================================
# CLASE USUARIO
# =========================================

class Usuario:

    def __init__(self, nombre, password, saldo=0, premium=False):
        self.nombre         = nombre
        self.password       = password
        self.saldo          = saldo
        self.premium        = premium
        self.historial      = []
        self.total_apostado = 0

    def puede_apostar(self, monto):
        return self.saldo >= monto

    def ya_aposto(self, evento_titulo):
        for a in self.historial:
            if a["evento"] == evento_titulo:
                return True
        return False

    def registrar_apuesta(self, evento_titulo, tipo, monto):
        self.saldo          -= monto
        self.total_apostado += monto
        self.historial.append({
            "evento":    evento_titulo,
            "tipo":      tipo,
            "monto":     monto,
            "resultado": "Pendiente"
        })

    def a_dict(self):
        return {
            "password":  self.password,
            "saldo":     self.saldo,
            "premium":   self.premium,
            "historial": self.historial,
            "apostado":  self.total_apostado
        }

    @classmethod
    def desde_dict(cls, nombre, datos):
        u = cls(
            nombre=nombre,
            password=datos["password"],
            saldo=datos["saldo"],
            premium=datos["premium"]
        )
        u.historial      = datos["historial"]
        u.total_apostado = datos["apostado"]
        return u

# =========================================
# CLASE EVENTO
# =========================================

class Evento:

    def __init__(self, titulo, noticia, temperatura="❄️ Frío", creador=None):
        self.titulo      = titulo
        self.noticia     = noticia
        self.temperatura = temperatura
        self.total_pozo  = 0
        self.apuestas_si = []
        self.apuestas_no = []
        self.activo      = True
        self.creador     = creador
        self.categoria   = "General"
        self.link        = ""
        self.chat = []

    def actualizar_temperatura(self):
        total = len(self.apuestas_si) + len(self.apuestas_no)
        if total >= 10:
            self.temperatura = "🚀 Explotando"
        elif total >= 6:
            self.temperatura = "🔥 Caliente"
        elif total >= 3:
            self.temperatura = "🌤 Tibio"
        else:
            self.temperatura = "❄️ Frío"

    def agregar_apuesta(self, nombre_usuario, monto, tipo):
        self.total_pozo += monto
        entrada = {"usuario": nombre_usuario, "monto": monto}
        if tipo == "Sí":
            self.apuestas_si.append(entrada)
        else:
            self.apuestas_no.append(entrada)
        self.actualizar_temperatura()

    def a_dict(self):
        return {
            "titulo":      self.titulo,
            "noticia":     self.noticia,
            "temperatura": self.temperatura,
            "total_pozo":  self.total_pozo,
            "apuestas_si": self.apuestas_si,
            "apuestas_no": self.apuestas_no,
            "activo":      self.activo,
            "creador":     self.creador,
            "categoria":   self.categoria,
            "link":        self.link,
            "chat":        self.chat 
        }

    @classmethod
    def desde_dict(cls, datos):
        e = cls(
            titulo=datos["titulo"],
            noticia=datos["noticia"],
            temperatura=datos["temperatura"],
            creador=datos.get("creador", None)
        )
        e.total_pozo  = datos["total_pozo"]
        e.apuestas_si = datos["apuestas_si"]
        e.apuestas_no = datos["apuestas_no"]
        e.activo      = datos["activo"]
        e.categoria   = datos.get("categoria", "General")
        e.link        = datos.get("link", "")
        e.chat        =datos.get("chat", [])
        return e

# =========================================
# SESSION STATE
# =========================================

if "pagina"             not in st.session_state:
    st.session_state.pagina             = "login"
if "usuario_actual"     not in st.session_state:
    st.session_state.usuario_actual     = None
if "evento_actual"      not in st.session_state:
    st.session_state.evento_actual      = 0
if "confirmar_eliminar" not in st.session_state:
    st.session_state.confirmar_eliminar = False
if "mostrar_crear"      not in st.session_state:
    st.session_state.mostrar_crear      = False
if "resultado_ia"       not in st.session_state:
    st.session_state.resultado_ia       = None

# =========================================
# AUTOCOMPLETE AL ARRANCAR
# =========================================

eventos_guardados = cargar_eventos()
if len([e for e in eventos_guardados if e["activo"]]) < 10 and GROQ_API_KEY:
    autocomplete_eventos()

# =========================================
# LOGIN
# =========================================

if st.session_state.pagina == "login":

    st.markdown("""
    <div class="bv-header">
        <div class="bv-logo">BETVISION</div>
        <div class="bv-tagline">Plataforma de predicciones — IA · En vivo</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="bv-divider"></div>', unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([1, 1.4, 1])
    with col_c:

        opcion   = st.radio("", ["Iniciar sesión", "Crear cuenta"], horizontal=True, label_visibility="collapsed")
        usuarios = cargar_usuarios()

        if opcion == "Iniciar sesión":

            usuario  = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")

            if st.button("Entrar", use_container_width=True):
                if not usuario or not password:
                    st.error("Completa todos los campos")
                elif usuario in usuarios:
                    if usuarios[usuario]["password"] == password:
                        st.session_state.usuario_actual = usuario
                        st.session_state.pagina         = "principal"
                        st.rerun()
                    else:
                        st.error("Contraseña incorrecta")
                else:
                    st.error("Usuario no encontrado")

        else:

            nuevo_usuario  = st.text_input("Nuevo usuario")
            nueva_password = st.text_input("Contraseña", type="password")
            confirmar      = st.text_input("Confirmar contraseña", type="password")
            saldo          = st.number_input("Saldo inicial", min_value=0)
            codigo_premium = st.text_input("Código premium (opcional)")

            if st.button("Crear cuenta", use_container_width=True):
                if not nuevo_usuario.strip():
                    st.error("El nombre no puede estar vacío")
                elif nuevo_usuario in usuarios:
                    st.error("Ese usuario ya existe")
                elif not nueva_password:
                    st.error("La contraseña no puede estar vacía")
                elif nueva_password != confirmar:
                    st.error("Las contraseñas no coinciden")
                else:
                    premium     = False
                    saldo_final = int(saldo)

                    if codigo_premium == "titimay990":
                        premium     = True
                        saldo_final = 200000

                    nuevo = Usuario(
                        nombre=nuevo_usuario,
                        password=nueva_password,
                        saldo=saldo_final,
                        premium=premium
                    )
                    usuarios[nuevo_usuario] = nuevo.a_dict()
                    guardar_usuarios(usuarios)
                    st.success("Cuenta creada. Ya puedes iniciar sesión.")

# =========================================
# PANTALLA PRINCIPAL
# =========================================

else:

    usuarios_dict = cargar_usuarios()
    usuario_obj   = Usuario.desde_dict(
        st.session_state.usuario_actual,
        usuarios_dict[st.session_state.usuario_actual]
    )

    # =====================================
    # SIDEBAR
    # =====================================

    with st.sidebar:

        nivel_nombre, nivel_min, nivel_max, nivel_pct = get_nivel(usuario_obj.total_apostado)
        avatar = "👑" if usuario_obj.premium else "👤"

        st.markdown(f"""
        <div class="profile-card">
            <div class="profile-avatar">{avatar}</div>
            <div class="profile-name">{usuario_obj.nombre}</div>
            <div class="profile-saldo">{fmt(usuario_obj.saldo)}</div>
            <div class="profile-saldo-label">Saldo disponible</div>
        </div>
        <div class="nivel-wrap">
            <div class="nivel-header">
                <span style="color:#A855F7">{nivel_nombre}</span>
                <span>{fmt(usuario_obj.total_apostado)} / {fmt(nivel_max)}</span>
            </div>
            <div class="nivel-bar-bg">
                <div class="nivel-bar-fill" style="width:{min(nivel_pct*100, 100):.0f}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">Ranking</div>', unsafe_allow_html=True)

        ranking = sorted(usuarios_dict.items(), key=lambda x: x[1]["apostado"], reverse=True)
        for i, (nombre, info) in enumerate(ranking[:5]):
            pos_cls = "rank-pos-1" if i == 0 else "rank-pos"
            crown   = "👑 " if info.get("premium") else ""
            st.markdown(f"""
            <div class="rank-item">
                <span class="rank-pos {pos_cls}">#{i+1}</span>
                <span class="rank-name">{crown}{nombre}</span>
                <span class="rank-amount">{fmt(info['apostado'])}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('<div class="section-title" style="margin-top:1rem">Historial</div>', unsafe_allow_html=True)

        if not usuario_obj.historial:
            st.markdown('<p style="font-size:0.8rem;color:#7A7A9A">Sin apuestas todavía</p>', unsafe_allow_html=True)
        else:
            for ap in usuario_obj.historial[-5:]:
                color_res    = "#00E676" if "Ganó" in ap["resultado"] else ("#FF3D57" if "Perdió" in ap["resultado"] else "#7A7A9A")
                titulo_corto = ap['evento'][:40] + ('...' if len(ap['evento']) > 40 else '')
                st.markdown(f"""
                <div class="hist-item">
                    <div class="evento">{titulo_corto}</div>
                    <div class="detalle">{ap['tipo']} · {fmt(ap['monto'])} · <span style="color:{color_res}">{ap['resultado']}</span></div>
                </div>
                """, unsafe_allow_html=True)

        st.divider()

        if st.button("Cerrar sesión", use_container_width=True):
            st.session_state.pagina         = "login"
            st.session_state.usuario_actual = None
            st.rerun()

        st.markdown("---")

        if not st.session_state.confirmar_eliminar:
            if st.button("🗑️ Eliminar cuenta", use_container_width=True):
                st.session_state.confirmar_eliminar = True
                st.rerun()
        else:
            st.warning("¿Seguro? Esta acción no se puede deshacer.")
            col_si, col_no = st.columns(2)
            with col_si:
                if st.button("Confirmar"):
                    usuarios_dict.pop(st.session_state.usuario_actual, None)
                    guardar_usuarios(usuarios_dict)
                    st.session_state.pagina             = "login"
                    st.session_state.usuario_actual     = None
                    st.session_state.confirmar_eliminar = False
                    st.rerun()
            with col_no:
                if st.button("Cancelar"):
                    st.session_state.confirmar_eliminar = False
                    st.rerun()

    # =====================================
    # HEADER
    # =====================================

    st.markdown("""
    <div class="bv-header" style="padding-top:0">
        <div class="bv-logo" style="font-size:2rem">BETVISION</div>
    </div>
    <div class="bv-divider"></div>
    """, unsafe_allow_html=True)

    # =====================================
    # PANEL PREMIUM — CREAR EVENTO
    # =====================================

    if usuario_obj.premium:

        if st.button("➕ Crear evento manual"):
            st.session_state.mostrar_crear = not st.session_state.mostrar_crear

        if st.session_state.mostrar_crear:
            with st.container(border=True):
                st.markdown('<div class="admin-title">Nuevo evento</div>', unsafe_allow_html=True)
                nuevo_titulo  = st.text_input("Pregunta del evento")
                nueva_noticia = st.text_area("Contexto / noticia", height=80)

                if st.button("✅ Publicar evento", use_container_width=True):
                    if not nuevo_titulo.strip():
                        st.error("El título no puede estar vacío")
                    elif not nueva_noticia.strip():
                        st.error("El contexto no puede estar vacío")
                    else:
                        eventos_actuales = cargar_eventos()
                        nuevo_evento     = Evento(
                            titulo=nuevo_titulo.strip(),
                            noticia=nueva_noticia.strip(),
                            creador=usuario_obj.nombre
                        )
                        eventos_actuales.append(nuevo_evento.a_dict())
                        guardar_eventos(eventos_actuales)
                        st.session_state.mostrar_crear = False
                        st.success("¡Evento publicado!")
                        st.rerun()

        st.markdown("---")

    # =====================================
    # NAVEGACIÓN EVENTOS
    # =====================================

    eventos_actuales = cargar_eventos()
    eventos_activos  = [e for e in eventos_actuales if e["activo"]]

    if not eventos_activos:
        st.info("No hay eventos activos en este momento.")
        st.stop()

    if st.session_state.evento_actual >= len(eventos_activos):
        st.session_state.evento_actual = len(eventos_activos) - 1

    idx     = st.session_state.evento_actual
    total_e = len(eventos_activos)

    st.markdown(f'<div class="event-counter">Evento {idx + 1} de {total_e}</div>', unsafe_allow_html=True)

    col_prev, col_next = st.columns(2)
    with col_prev:
        if st.button("⬅️ Anterior", use_container_width=True, disabled=(idx == 0)):
            st.session_state.evento_actual -= 1
            st.rerun()
    with col_next:
        if st.button("Siguiente ➡️", use_container_width=True, disabled=(idx >= total_e - 1)):
            st.session_state.evento_actual += 1
            st.rerun()

    dots_html = '<div class="dots-nav">'
    for i in range(min(total_e, 10)):
        cls = "dot dot-active" if i == idx else "dot"
        dots_html += f'<div class="{cls}"></div>'
    if total_e > 10:
        dots_html += f'<span style="font-size:0.65rem;color:#7A7A9A;margin-left:4px">+{total_e-10}</span>'
    dots_html += '</div>'
    st.markdown(dots_html, unsafe_allow_html=True)

    # =====================================
    # TARJETA DEL EVENTO
    # =====================================

    evento_data = eventos_activos[idx]
    evento_obj  = Evento.desde_dict(evento_data)

    monto_si = sum(a["monto"] for a in evento_obj.apuestas_si)
    monto_no = sum(a["monto"] for a in evento_obj.apuestas_no)
    total_si = len(evento_obj.apuestas_si)
    total_no = len(evento_obj.apuestas_no)

    if evento_obj.total_pozo > 0:
        pct_si = round((monto_si / evento_obj.total_pozo) * 100)
    else:
        pct_si = 50
    pct_no = 100 - pct_si

    temp_label   = evento_obj.temperatura
    creador_html = f'<div class="creador-tag">👑 Creado por {evento_obj.creador}</div>' if evento_obj.creador else ""
    link_html    = f'<a class="noticia-link" href="{evento_obj.link}" target="_blank">📰 Ver noticia fuente</a>' if evento_obj.link else ""

    # Tarjeta dividida en partes para que Streamlit renderice el HTML correctamente
    st.markdown(
        '<div class="event-card">'
        '<div>' + badge_html(evento_obj.categoria) +
        '<span class="badge badge-activo">ACTIVO</span>'
        '<span class="badge badge-general">' + temp_label + '</span></div>' +
        creador_html +
        '<div class="event-title">' + evento_obj.titulo + '</div>'
        '<div class="event-context">' + evento_obj.noticia + '</div>' +
        link_html + '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="pozo-display">'
        '<div class="pozo-label">Pozo total acumulado</div>'
        '<div class="pozo-amount">' + fmt(evento_obj.total_pozo) + '</div>'
        '<div class="pozo-sub">' + str(total_si + total_no) + ' participantes</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="stats-row">'
        '<div class="stat-chip"><div class="val">' + str(total_si) + '</div><div class="lbl">Votan Sí</div></div>'
        '<div class="stat-chip"><div class="val">' + str(pct_si) + '%</div><div class="lbl">Prob. Sí</div></div>'
        '<div class="stat-chip"><div class="val">' + str(pct_no) + '%</div><div class="lbl">Prob. No</div></div>'
        '<div class="stat-chip"><div class="val">' + str(total_no) + '</div><div class="lbl">Votan No</div></div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="odds-wrap">'
        '<div class="odds-label"><span>SÍ · ' + fmt(monto_si) + '</span><span>NO · ' + fmt(monto_no) + '</span></div>'
        '<div class="odds-bar">'
        '<div class="odds-si" style="width:' + str(pct_si) + '%">SÍ ' + str(pct_si) + '%</div>'
        '<div class="odds-no" style="width:' + str(pct_no) + '%">NO ' + str(pct_no) + '%</div>'
        '</div></div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    # =====================================
    # PANEL PREMIUM — CERRAR EVENTO
    # =====================================

    if usuario_obj.premium:

        st.markdown('<div class="admin-panel"><div class="admin-title">Panel de administración</div></div>', unsafe_allow_html=True)

        comision_preview  = int(evento_obj.total_pozo * 0.08)
        pozo_neto_preview = evento_obj.total_pozo - comision_preview
        st.caption(f"Al cerrar: {fmt(pozo_neto_preview)} a ganadores · Tu comisión: {fmt(comision_preview)}")

        if st.button("🤖 Cerrar evento — IA decide el ganador", use_container_width=True):
            with st.spinner("La IA está analizando el resultado..."):
                resultado, justificacion, _ = groq_decide_ganador(
                    evento_obj.titulo,
                    evento_obj.noticia
                )
                st.session_state.resultado_ia = {
                    "resultado":     resultado,
                    "justificacion": justificacion
                }
                st.rerun()

        if st.session_state.resultado_ia:
            r = st.session_state.resultado_ia
            st.info(f"🤖 IA dice: **{r['resultado']}** — {r['justificacion']}")
            col_conf, col_cancel = st.columns(2)
            with col_conf:
                if st.button("✅ Confirmar y cerrar", use_container_width=True):
                    comision, pozo_neto, devuelto = cerrar_evento(
                        evento_obj, r["resultado"], r["justificacion"],
                        eventos_actuales, st.session_state.usuario_actual
                    )
                    st.session_state.resultado_ia  = None
                    st.session_state.evento_actual = max(0, idx - 1)
                    st.balloons()
                    st.success("Evento cerrado." if not devuelto else "↩️ Dinero devuelto.")
                    st.rerun()
            with col_cancel:
                if st.button("✏️ Decidir manualmente", use_container_width=True):
                    st.session_state.resultado_ia = None
                    st.rerun()

        st.markdown("##### O decide manualmente:")
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            if st.button("🏆 Gana el SÍ", use_container_width=True):
                comision, pozo_neto, devuelto = cerrar_evento(
                    evento_obj, "Sí", "Decisión manual.",
                    eventos_actuales, st.session_state.usuario_actual
                )
                st.session_state.evento_actual = max(0, idx - 1)
                st.balloons()
                st.success(f"Cerrado. Ganadores: {fmt(pozo_neto)}" if not devuelto else "↩️ Dinero devuelto.")
                st.rerun()
        with col_g2:
            if st.button("🏆 Gana el NO", use_container_width=True):
                comision, pozo_neto, devuelto = cerrar_evento(
                    evento_obj, "No", "Decisión manual.",
                    eventos_actuales, st.session_state.usuario_actual
                )
                st.session_state.evento_actual = max(0, idx - 1)
                st.balloons()
                st.success(f"Cerrado. Ganadores: {fmt(pozo_neto)}" if not devuelto else "↩️ Dinero devuelto.")
                st.rerun()

        st.markdown("---")

    # =====================================
    # APOSTAR
    # =====================================
    render_live_chat(evento_data, eventos_actuales, st.session_state.usuario_actual)
    st.markdown('<div class="section-title">Realizar apuesta</div>', unsafe_allow_html=True)

    if usuario_obj.ya_aposto(evento_obj.titulo):
        st.info("✅ Ya realizaste una apuesta en este evento.")
    else:

        monto_texto  = st.text_input("Monto (ej: 10.000)", key=f"monto_{evento_obj.titulo}")
        monto        = 0
        monto_valido = False

        try:
            monto = int(monto_texto.replace(".", "").replace(",", "").replace(" ", ""))
            if monto < 1000:
                st.caption("⚠️ Mínimo $1.000")
            else:
                monto_valido = True
                st.caption(f"Apostarás: {fmt(monto)}")
        except:
            if monto_texto:
                st.caption("⚠️ Ingresa solo números, ej: 10.000")
                
        col1, col2 = st.columns(2)

        with col1:
            if st.button(f"✅ Apostar SÍ — {pct_si}%", use_container_width=True):
                if not monto_valido:
                    st.error("Monto inválido (mínimo $1.000)")
                elif not usuario_obj.puede_apostar(monto):
                    st.error(f"Saldo insuficiente. Tienes {fmt(usuario_obj.saldo)}")
                else:
                    usuario_obj.registrar_apuesta(evento_obj.titulo, "Sí", monto)
                    evento_obj.agregar_apuesta(usuario_obj.nombre, monto, "Sí")
                    usuarios_dict[usuario_obj.nombre] = usuario_obj.a_dict()
                    guardar_usuarios(usuarios_dict)
                    for ev in eventos_actuales:
                        if ev["titulo"] == evento_obj.titulo:
                            ev.update(evento_obj.a_dict())
                            break
                    guardar_eventos(eventos_actuales)
                    msg_sistema = f"{usuario_obj.nombre} apostó {fmt(monto)} al SÍ"
                    agregar_mensaje_chat(eventos_actuales, evento_obj.titulo, "sistema", "sistema", msg_sistema)
                    eventos_actuales = cargar_eventos()
                    respuesta = random.choice(_RESPUESTAS_SI)
                    agregar_mensaje_chat(eventos_actuales, evento_obj.titulo, "ia", "BetVision IA", respuesta)
                    eventos_actuales = cargar_eventos()
                    ev_fresco = next((e for e in eventos_actuales if e["titulo"] == evento_obj.titulo), None)
                    if ev_fresco and debe_intervenir_ia(ev_fresco.get("chat", [])):
                        contexto   = " | ".join(m["texto"] for m in ev_fresco["chat"][-5:] if m["tipo"] != "ia")
                        comentario = groq_comentario_ia(evento_obj.titulo, evento_obj.categoria, contexto)
                        agregar_mensaje_chat(eventos_actuales, evento_obj.titulo, "ia", "BetVision IA", comentario)
                    st.success(f"¡Apuesta de {fmt(monto)} al SÍ registrada!")
                    st.rerun()
        with col2:
            if st.button(f"❌ Apostar NO — {pct_no}%", use_container_width=True):
                if not monto_valido:
                    st.error("Monto inválido (mínimo $1.000)")
                elif not usuario_obj.puede_apostar(monto):
                    st.error(f"Saldo insuficiente. Tienes {fmt(usuario_obj.saldo)}")
                else:
                    usuario_obj.registrar_apuesta(evento_obj.titulo, "No", monto)
                    evento_obj.agregar_apuesta(usuario_obj.nombre, monto, "No")
                    usuarios_dict[usuario_obj.nombre] = usuario_obj.a_dict()
                    guardar_usuarios(usuarios_dict)
                    for ev in eventos_actuales:
                        if ev["titulo"] == evento_obj.titulo:
                            ev.update(evento_obj.a_dict())
                            break
                    guardar_eventos(eventos_actuales)
                    msg_sistema = f"{usuario_obj.nombre} apostó {fmt(monto)} al NO"
                    agregar_mensaje_chat(eventos_actuales, evento_obj.titulo, "sistema", "sistema", msg_sistema)
                    eventos_actuales = cargar_eventos()
                    respuesta = random.choice(_RESPUESTAS_NO)
                    agregar_mensaje_chat(eventos_actuales, evento_obj.titulo, "ia", "BetVision IA", respuesta)
                    eventos_actuales = cargar_eventos()
                    ev_fresco = next((e for e in eventos_actuales if e["titulo"] == evento_obj.titulo), None)
                    if ev_fresco and debe_intervenir_ia(ev_fresco.get("chat", [])):
                        contexto   = " | ".join(m["texto"] for m in ev_fresco["chat"][-5:] if m["tipo"] != "ia")
                        comentario = groq_comentario_ia(evento_obj.titulo, evento_obj.categoria, contexto)
                        agregar_mensaje_chat(eventos_actuales, evento_obj.titulo, "ia", "BetVision IA", comentario)
                    st.success(f"¡Apuesta de {fmt(monto)} al NO registrada!")
                    st.rerun()
