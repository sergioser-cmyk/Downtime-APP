
# app_missioni_story_lock_save.py
# - Missione/mod casuali bloccati (ripesca manuale)
# - Oggetti sempre visibili come checkbox
# - Salvataggio profilo personaggio + inventario per NOME (un file per personaggio, ricaricabile/editabile)
# - Selettore stile e lunghezza racconto
#
# Avvio: pip install streamlit
#        streamlit run app_missioni_story_lock_save.py
import json
import random
import importlib.util
from pathlib import Path
import tempfile
import re
import streamlit as st

st.set_page_config(page_title="Downtime Mission Runner", page_icon="🎲", layout="wide")
st.title("🎲 Downtime Mission Runner")

# === Cartella profili ===
PROFILE_DIR = Path(__file__).parent / "profiles"
PROFILE_DIR.mkdir(exist_ok=True)

def sanitize_name(name:str)->str:
    return re.sub(r"[^A-Za-z0-9_\- ]","", name).strip()

def profile_path(name:str)->Path:
    return PROFILE_DIR / f"{sanitize_name(name)}.json"

def list_profiles():
    return sorted([p.stem for p in PROFILE_DIR.glob("*.json")])

def save_profile(name, data:dict):
    p = profile_path(name)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return p

def load_profile(name):
    p = profile_path(name)
    if not p.exists(): return None
    return json.loads(p.read_text(encoding="utf-8"))

# --- Sidebar: sorgente ---
st.sidebar.header("Sorgente dati (.py)")
uploaded = st.sidebar.file_uploader("Carica il file genera_manuale_downtime_A4_v6.py", type=["py"])
src_path_input = st.sidebar.text_input("Oppure percorso locale del file", "genera_manuale_downtime_A4_v6.py")
if st.sidebar.button("Ricarica dati"):
    st.cache_resource.clear()
    for k in ["mission_idx","auto_difficulty","auto_mods","owned_items","rolled_d20"]:
        if k in st.session_state: del st.session_state[k]

# cache per modulo
@st.cache_resource(show_spinner=True)
def load_module_from_file(path_str: str):
    p = Path(path_str)
    if not p.exists():
        raise FileNotFoundError(f"File non trovato: {p}")
    spec = importlib.util.spec_from_file_location(p.stem, str(p))
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = str(p)
    spec.loader.exec_module(mod)
    return mod, str(p)

@st.cache_resource(show_spinner=True)
def load_module_from_bytes(bytes_data: bytes, filename: str):
    tmpdir = Path(tempfile.mkdtemp(prefix="dmr_lock_save_"))
    path = tmpdir / filename
    path.write_bytes(bytes_data)
    spec = importlib.util.spec_from_file_location(path.stem, str(path))
    mod = importlib.util.module_from_spec(spec)
    mod.__file__ = str(path)
    spec.loader.exec_module(mod)
    return mod, str(path)

# Carica modulo
mod = None
loaded_from = None
try:
    if uploaded is not None:
        mod, loaded_from = load_module_from_bytes(uploaded.read(), uploaded.name)
    else:
        mod, loaded_from = load_module_from_file(src_path_input)
except Exception as e:
    st.error("❌ Impossibile caricare il modulo sorgente.")
    st.exception(e)
    st.stop()

st.success(f"✅ Sorgente caricato da: **{loaded_from}**")

# --- Lettura attributi principali ---
def need(attr):
    if not hasattr(mod, attr):
        st.error(f"Manca l'attributo **{attr}** nel file sorgente.")
        st.stop()
    return getattr(mod, attr)

CD_BASE = need("CD")
REWARDS = need("REWARDS")
FAILURES = need("FAILURES")
CLASSES = need("CLASSES")
STAT_MAP = need("STAT_MAP")

classify_activity = getattr(mod, "classify_activity", None)
if classify_activity is None:
    def classify_activity(title, desc, cls):
        t = (title + " " + desc + " " + cls).lower()
        if any(k in t for k in ["spionag","infiltr","furto","scasso","sabotagg"]): return "infiltrazione"
        if any(k in t for k in ["scorta","difesa","guardia","protezione"]): return "scorta_difesa"
        if any(k in t for k in ["negozia","diplomaz","intermedia","disputa"]): return "negoziazione"
        if any(k in t for k in ["caccia","traccia","mostro","preda"]): return "caccia"
        if any(k in t for k in ["artigian","ripara","alchem","incanta"]): return "artigianato"
        if any(k in t for k in ["ritual","sigill","oracol"]): return "rituale"
        if any(k in t for k in ["torneo","duello"]): return "torneo"
        if any(k in t for k in ["lezion","addestr","evento"]): return "professionale"
        if any(k in t for k in ["raccog","erbor","pesca","mapp"]): return "raccolta"
        return "generico"

def table_from(attr, default=None):
    f = getattr(mod, attr, None)
    if callable(f):
        try:
            return f()
        except Exception:
            pass
    return default

GENERIC_TABLE = [
    ["Range","Fattore","Mod","Nota"],
    ["1–2","Informazioni utili",-1,""],
    ["3–4","Ambiente avverso",+1,""],
    ["5–6","Aiuto qualificato",-1,""],
    ["7–8","Tempo ristretto",+1,""],
    ["9–10","Vincolo legale",+1,""],
    ["11–12","Contingenza prevista",-1,""],
]

roll_rows_map = {
    "caccia":          table_from("roll_rows_caccia", GENERIC_TABLE),
    "negoziazione":    table_from("roll_rows_negoziazione", GENERIC_TABLE),
    "raccolta":        table_from("roll_rows_raccolta", GENERIC_TABLE),
    "scorta_difesa":   table_from("roll_rows_scorta", GENERIC_TABLE),
    "infiltrazione":   table_from("roll_rows_infiltrazione", GENERIC_TABLE),
    "torneo":          table_from("roll_rows_torneo", GENERIC_TABLE),
    "artigianato":     table_from("roll_rows_artigianato", GENERIC_TABLE),
    "rituale":         table_from("roll_rows_rituale", GENERIC_TABLE),
    "professionale":   table_from("roll_rows_professionale", GENERIC_TABLE),
    "generico":        table_from("roll_rows_generico", GENERIC_TABLE),
}

class_bonus_rows = getattr(mod, "class_bonus_rows", None)
items_rows = getattr(mod, "items_rows", None)
extract_relevant_stats = getattr(mod, "extract_relevant_stats", None)

if class_bonus_rows is None:
    def class_bonus_rows(cls, category):
        return [["Classe","Vs","Mod"]]
if items_rows is None:
    def items_rows(category):
        return [["Item","Mod","Nota"]]
if extract_relevant_stats is None:
    def extract_relevant_stats(text):
        names = list(STAT_MAP.keys()) if isinstance(STAT_MAP, dict) else ["Forza","Destrezza","Costituzione","Intelligenza","Saggezza","Carisma"]
        for n in names:
            if n.lower() in text.lower():
                return n
        return names[0]

# --- Util ---
def parse_int(s):
    try:
        return int(str(s).replace("+","").replace("−","-").replace("–","-"))
    except Exception:
        return 0
def stat_mod_from_value(v:int)->int:
    if v <= 11: return +2
    if 12 <= v <= 15: return +1
    if v == 16: return 0
    if v == 17: return -1
    return -2
def header_table_to_options(rows):
    opts = []
    for r in rows[1:]:
        if len(r) >= 4:
            rng, label, modtxt, nota = r[:4]
            opts.append((label, parse_int(modtxt), nota, rng))
        elif len(r) == 3:
            a, b, c = r
            opts.append((a, parse_int(b), c, ""))
    return opts
def pick_auto_modifiers(options, k=1):
    if not options: return []
    nonzero = [o for o in options if o[1] != 0]
    zero = [o for o in options if o[1] == 0]
    pool = nonzero + zero
    k = min(k, len(pool))
    return random.sample(pool, k=k)
def class_bonus_for(cls_name, category):
    rows = class_bonus_rows(cls_name, category)
    total, tips = 0, []
    for r in rows[1:]:
        if len(r) >= 3:
            total += parse_int(r[2])
            tips.append((r[1], parse_int(r[2])))
    return total, tips
def items_for_category(category):
    rows = items_rows(category)
    opts = []
    for r in rows[1:]:
        if len(r) >= 3:
            name, modtxt, nota = r[:3]
            opts.append((name, parse_int(modtxt), nota))
    return opts
def compute_cd(base, mod_cat, mod_stat, mod_items, mod_class, mod_custom):
    return max(5, base + mod_cat + mod_stat + mod_items + mod_class + mod_custom)

# --- Generatore di storia con stile/lunghezza ---
def generate_story(result, cls, name, title, descr, category, difficulty, cd_final, d20_value, selected_mods, owned_items, style, length):
    # frasi per stile
    styles = {
        "Epico": {
            "open_success": ["Gli dei sorridono al tuo ardire.", "Il fato stesso ha piegato il ginocchio alla tua impresa."],
            "open_fail": ["Il cielo si è fatto di piombo.", "Gli auspici hanno voltato il capo."],
            "closer_success": ["Il tuo nome riecheggia nelle sale cantato dai bardi.", "La gloria si incide nell'acciaio e nella memoria."],
            "closer_fail": ["Il ferro non trema, ma l'animo impara.", "Ogni ferita è un giuramento per il domani."]
        },
        "Ironico": {
            "open_success": ["E contro ogni previsione, ha funzionato.", "Chi l’avrebbe detto? Anche il caos a volte aiuta."],
            "open_fail": ["Beh, poteva andare peggio. Forse.", "Appunto sul diario: non rifarlo così."],
            "closer_success": ["Il committente fingeva nonchalance, ma sorrideva anche lui.", "Un brindisi, e avanti la prossima."],
            "closer_fail": ["Almeno hai una storia divertente da raccontare.", "Risate amare oggi, esperienza domani."]
        },
        "Noir": {
            "open_success": ["Notti lunghe, ombre più lunghe. Ma la pista era quella giusta.", "Il fumo in gola e una verità finalmente chiara."],
            "open_fail": ["La città masticava e sputava sogni.", "Il caso sembrava chiuso, ma non a tuo favore."],
            "closer_success": ["Qualcuno pagherà un conto più salato, ma non tu.", "Un altro tassello al mosaico sporco della città."],
            "closer_fail": ["Il neon tremola. Domani si ricomincia.", "Le ombre sono pazienti. Anche tu."]
        },
        "Cronaca": {
            "open_success": ["Operazione condotta con esito positivo.", "La procedura ha rispettato i parametri di successo."],
            "open_fail": ["L’operazione non ha raggiunto gli obiettivi previsti.", "La procedura ha incontrato criticità rilevanti."],
            "closer_success": ["Output conforme alle aspettative di stakeholder e budget.", "Risultati tracciati. Chiudi report."],
            "closer_fail": ["Azioni correttive consigliate prima del prossimo tentativo.", "Lezioni apprese registrate."]
        },
    }
    verbs = {"infiltrazione":("infiltrandoti","passi felpati","ombre"),
             "caccia":("braccando","piste e tracce","selva"),
             "negoziazione":("trattando","parole misurate","sale del consiglio"),
             "scorta_difesa":("scortando","guardia alta","strade insidiose"),
             "raccolta":("raccogliendo","pazienza e metodo","campi e botteghe"),
             "artigianato":("forgiando","mani esperte","officine"),
             "rituale":("intonando","cerchi di gesso","candele e sigilli"),
             "torneo":("duellando","colpi misurati","arene"),
             "professionale":("lavorando","gesti precisi","laboratori"),
             "generico":("agendo","attenzione vigile","vicoli e piazze")}
    v_ing, v_detail, v_place = verbs.get(category, verbs["generico"])

    style_dict = styles.get(style, styles["Cronaca"])
    intro = random.choice(style_dict["open_success" if result else "open_fail"])

    mod_bits = [f"{label} ({'+' if m>0 else ''}{m})" for (label, m, nota, rng) in selected_mods] if selected_mods else []
    items_bits = owned_items or []

    core = [
        f"{name}, {cls}, ti sei mosso {v_ing} nella missione **{title}** ({category}).",
        f"Il contesto richiedeva {v_detail} tra {v_place}. Difficoltà **{difficulty}**, CD **{cd_final}**.",
        f"Tiro **d20={d20_value}**: {'pari/superiore alla' if result else 'sotto la'} CD."
    ]
    if mod_bits: core.append(f"Fattori chiave: {', '.join(mod_bits)}.")
    if items_bits: core.append(f"Oggetti impiegati: {', '.join(items_bits)}.")

    closer = random.choice(style_dict["closer_success" if result else "closer_fail"])

    # lunghezza
    if length == "Breve":
        parts = [intro] + core[:2] + [closer]
    elif length == "Medio":
        parts = [intro] + core + [closer]
    else:  # Lungo
        extra = [
            "Un dettaglio sfuggito all’inizio si è rivelato decisivo.",
            "Le voci in città già ricamano la versione dei fatti.",
            "Un alleato silenzioso ha spianato la strada al momento giusto.",
            "Qualcosa, tuttavia, resta in sospeso: un nome, un indizio, una promessa."
        ]
        random.shuffle(extra)
        parts = [intro] + core + extra[:2] + [closer]

    return " ".join(parts).strip()

# --- Stato bloccato per scelte casuali ---
def reset_random_state():
    for k in ["mission_idx","auto_difficulty","auto_mods","rolled_d20"]:
        if k in st.session_state:
            del st.session_state[k]

# === Sezione profilo ===
st.subheader("Profilo personaggio")
colp1, colp2, colp3 = st.columns([2,2,2])
with colp1:
    char_name = st.text_input("Nome personaggio", value=st.session_state.get("char_name",""))
with colp2:
    # elenco profili già esistenti
    existing = list_profiles()
    load_sel = st.selectbox("Carica profilo esistente", ["—"] + existing)
with colp3:
    if st.button("📥 Carica profilo") and load_sel != "—":
        data = load_profile(load_sel)
        if data:
            # aggiorna UI/state
            st.session_state["char_name"] = load_sel
            st.session_state["class_key"] = data.get("class","Guerriero")
            for stat, val in data.get("stats", {}).items():
                st.session_state[f"stat_{stat}"] = val
            st.session_state["owned_items"] = data.get("owned_items", {})
            st.success(f"Profilo '{load_sel}' caricato.")
            reset_random_state()
        else:
            st.warning("Profilo non trovato o corrotto.")

# Modalità
mode = st.radio("Modalità", ["Manuale", "Semi-automatica", "Completamente automatica"], horizontal=True, key="mode_key")
st.session_state.setdefault("last_class", None)
st.session_state.setdefault("last_mode", None)

# Scheda PG
st.subheader("Scheda personaggio")
cols = st.columns([1,2,2,2])
with cols[0]:
    pg_class = st.selectbox("Classe", sorted(CLASSES.keys()), key="class_key")
with cols[1]:
    st.markdown("**Caratteristiche**")
    STAT_ORDER = list(STAT_MAP) if isinstance(STAT_MAP, dict) else ["Forza","Destrezza","Costituzione","Intelligenza","Saggezza","Carisma"]
    stat_cols = st.columns(3)
    stats = {}
    for i, stat in enumerate(STAT_ORDER):
        with stat_cols[i%3]:
            stats[stat] = st.number_input(stat, 1, 30, value=16 if stat in ("Forza","Destrezza") else 12, key=f"stat_{stat}")
with cols[2]:
    st.markdown("**Inventario**")
    st.write("Gli oggetti utili verranno mostrati più sotto e resteranno spuntati finché salvi/carichi il profilo.")
with cols[3]:
    allow_multi_mods = st.checkbox("Seleziona **uno o più** modificatori", value=True, key="multi_mods")
    # Selettori stile/lunghezza racconto
    story_style = st.selectbox("Stile racconto", ["Epico","Ironico","Noir","Cronaca"], key="story_style")
    story_len = st.selectbox("Lunghezza racconto", ["Breve","Medio","Lungo"], key="story_len")

# Bottoni salva profilo
colsave1, colsave2 = st.columns([1,3])
with colsave1:
    if st.button("💾 Salva profilo"):
        nm = sanitize_name(char_name or st.session_state.get("char_name",""))
        if not nm:
            st.warning("Inserisci un **Nome personaggio** prima di salvare.")
        else:
            st.session_state["char_name"] = nm
            data = {
                "name": nm,
                "class": pg_class,
                "stats": {s: int(stats[s]) for s in STAT_ORDER},
                "owned_items": st.session_state.get("owned_items", {})
            }
            p = save_profile(nm, data)
            st.success(f"Profilo salvato: {p.name}")
with colsave2:
    st.caption("Il salvataggio è **uno per personaggio** (identificato dal nome). Salvando di nuovo sovrascrivi il profilo.")

# reset se cambiano classe o modalità
if st.session_state["last_class"] != pg_class or st.session_state["last_mode"] != mode:
    reset_random_state()
st.session_state["last_class"] = pg_class
st.session_state["last_mode"] = mode

# --- Missione ---
st.subheader("Missione")
missions = CLASSES[pg_class]

if mode == "Manuale":
    m_title = st.selectbox("Scegli la missione", [m[0] for m in missions], key="manual_mission_title")
    mission = [m for m in missions if m[0]==m_title][0]
else:
    if "mission_idx" not in st.session_state:
        st.session_state["mission_idx"] = random.randrange(len(missions))
    mission = missions[st.session_state["mission_idx"]]
    cols_btn = st.columns([1,2,2,2])
    with cols_btn[0]:
        if st.button("🎲 Ripesca missione"):
            st.session_state["mission_idx"] = random.randrange(len(missions))
            for k in ["auto_mods","rolled_d20"]:
                if k in st.session_state: del st.session_state[k]
            mission = missions[st.session_state["mission_idx"]]
    st.info(f"Missione estratta: **{mission[0]}**")

title, descr, stat_text, durata = mission

# Difficoltà
if mode == "Completamente automatica":
    if "auto_difficulty" not in st.session_state:
        st.session_state["auto_difficulty"] = random.choice(list(CD_BASE.keys()))
    difficulty = st.session_state["auto_difficulty"]
    col_dif = st.columns([1,3,3,3])
    with col_dif[0]:
        if st.button("🎯 Ripesca difficoltà"):
            st.session_state["auto_difficulty"] = random.choice(list(CD_BASE.keys()))
            difficulty = st.session_state["auto_difficulty"]
    st.info(f"Difficoltà estratta: **{difficulty}**")
else:
    difficulty = st.selectbox("Difficoltà", list(CD_BASE.keys()), key="difficulty_select")

cd_base = CD_BASE[difficulty]
st.write(f"CD base: **{cd_base}**")

category = classify_activity(title, descr, pg_class)
st.write(f"Categoria stimata: **{category}**")

rows = roll_rows_map.get(category, roll_rows_map["generico"])
options = header_table_to_options(rows)

# Modificatori
st.markdown("**Modificatori della missione (tabella d12)**")
selected_mods = []
if mode == "Completamente automatica":
    if "auto_mods" not in st.session_state:
        k = random.choice([1,2])
        st.session_state["auto_mods"] = pick_auto_modifiers(options, k=k)
    selected_mods = st.session_state["auto_mods"]
    for label, m, nota, rng in selected_mods:
        st.write(f"- {label} ({'+' if m>0 else ''}{m}) — {nota}")
    if st.button("🔁 Ripesca modificatori"):
        k = random.choice([1,2])
        st.session_state["auto_mods"] = pick_auto_modifiers(options, k=k)
        selected_mods = st.session_state["auto_mods"]
elif mode == "Semi-automatica":
    labels = [f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" for o in options]
    chosen = st.multiselect("Seleziona uno o più fattori:", labels, key="mods_multiselect")
    selected_mods = [o for o in options if f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" in chosen]
    if st.button("➕ Aggiungi 1 fattore casuale"):
        sel = random.choice(options)
        if f"{sel[0]} ({'+' if sel[1]>0 else ''}{sel[1]}) — {sel[2]}" not in st.session_state.get("mods_multiselect", []):
            st.session_state["mods_multiselect"] = st.session_state.get("mods_multiselect", []) + [f"{sel[0]} ({'+' if sel[1]>0 else ''}{sel[1]}) — {sel[2]}"]
            selected_mods = [o for o in options if f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" in st.session_state["mods_multiselect"]]
else:
    if allow_multi_mods:
        labels = [f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" for o in options]
        chosen = st.multiselect("Seleziona uno o più fattori:", labels, key="mods_manual")
        selected_mods = [o for o in options if f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" in chosen]
    else:
        one = st.selectbox("Seleziona un singolo fattore:", [f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" for o in options], key="mod_single")
        selected_mods = [o for o in options if f"{o[0]} ({'+' if o[1]>0 else ''}{o[1]}) — {o[2]}" == one]

mod_cat = sum(o[1] for o in selected_mods) if selected_mods else 0

# Stat-mod
key_stats_text = extract_relevant_stats(stat_text)
choices = [s.strip() for s in key_stats_text.replace(" e ", " o ").split(" o ") if s.strip() in stats]
best_stat = max(choices, key=lambda s: stats[s]) if choices else (list(STAT_MAP)[0] if isinstance(STAT_MAP, dict) else "Forza")
stat_value = stats.get(best_stat, 12)
mod_stat = stat_mod_from_value(stat_value)

# Oggetti (checkbox sempre visibili) + persistenza
cat_items = items_for_category(category)
st.subheader("Oggetti utili per questa categoria")
if "owned_items" not in st.session_state:
    st.session_state["owned_items"] = {}
cols = st.columns(3)
for idx, (name, m, nota) in enumerate(cat_items):
    with cols[idx % 3]:
        key = f"item_{category}_{name}"
        current = st.session_state["owned_items"].get(key, False)
        val = st.checkbox(f"{name} ({'+' if m>0 else ''}{m})", value=current, help=nota, key=key)
        st.session_state["owned_items"][key] = val

owned_items = [name for (name, m, nota) in cat_items if st.session_state["owned_items"].get(f"item_{category}_{name}", False)]
mod_items = sum(m for (name, m, nota) in cat_items if st.session_state["owned_items"].get(f"item_{category}_{name}", False))

# Bonus di classe
mod_class, class_tips = class_bonus_for(pg_class, category)

# Extra
mod_custom = st.number_input("Altri modificatori (house rule)", min_value=-10, max_value=10, value=0, key="mod_custom")

cd_final = compute_cd(cd_base, mod_cat, mod_stat, mod_items, mod_class, mod_custom)

with st.expander("Breakdown CD"):
    st.write(f"**Base** {cd_base}")
    st.write(f"**Missione (tabella d12)** {mod_cat} — {', '.join([f'{o[0]} ({o[1]})' for o in selected_mods]) if selected_mods else '—'}")
    st.write(f"**Stat** ({best_stat}={stat_value}) → {mod_stat}")
    st.write(f"**Oggetti** {mod_items} — {', '.join(owned_items) if owned_items else '—'}")
    st.write(f"**Bonus di classe** {mod_class} — {', '.join([f'{tip[0]} ({tip[1]})' for tip in class_tips]) if class_tips else '—'}")
    st.write(f"**Extra** {mod_custom}")
    st.markdown(f"**CD finale: {cd_final}**")

# Tiro (bloccato)
st.subheader("Tiro (d20)")
colA, colB = st.columns([1,3])
with colA:
    roll_mode = st.radio("Tiro", ["Tiro in app","Inserisco il mio d20"], horizontal=True, key="roll_mode")

result = None
d20 = None
if roll_mode == "Tiro in app":
    if st.button("Lancia d20"):
        st.session_state["rolled_d20"] = random.randint(1,20)
if "rolled_d20" in st.session_state and roll_mode == "Tiro in app":
    d20 = st.session_state["rolled_d20"]
    st.info(f"Hai tirato **{d20}** (bloccato finché non ripesca missione/modificatori)")
    result = d20 >= cd_final
elif roll_mode != "Tiro in app":
    d20 = st.number_input("Inserisci d20 reale", 1, 20, value=10, key="manual_d20")
    result = d20 >= cd_final

# Esito + Racconto con stile/lunghezza
def rewards_text(difficulty):
    rw = REWARDS.get(difficulty, {})
    parts = []
    if rw.get('mo'): parts.append(rw['mo'])
    if rw.get('xp'): parts.append(rw['xp'])
    if rw.get('bonus'): parts.append(rw['bonus'])
    return " • ".join(parts) if parts else "—"

if result is not None:
    st.subheader("Esito")
    if result:
        st.success(f"**Successo!** Ricompense: {rewards_text(difficulty)}")
    else:
        social = ("negoziazione", "professionale", "artigianato")
        if category in social:
            penalty = FAILURES.get("reputazione", "Reputazione danneggiata")
        else:
            penalty = FAILURES.get("piccola_ferita", "Piccola ferita")
        st.error(f"**Fallimento.** Conseguenza: {penalty}")

    # Racconto
    if st.checkbox("Genera racconto", value=True, key="story_toggle"):
        nm = st.session_state.get("char_name", char_name or "Anonimo")
        story = generate_story(result, pg_class, nm, title, descr, category, difficulty, cd_final, d20, selected_mods, owned_items, st.session_state["story_style"], st.session_state["story_len"])
        st.write(story)
        st.download_button("Scarica racconto (.txt)", data=story.encode("utf-8"), file_name="racconto_missione.txt")

st.caption("Le scelte casuali restano **stabili** finché non premi i bottoni di ripesca. Un profilo per personaggio (per nome), modificabile e risalvabile.")
