# -*- coding: utf-8 -*-
# Manuale delle attività di downtime – D&D 5e – Livelli 7–10 (A4)
# v6:
# - Script completo e autosufficiente
# - Stili “v3” ripristinati (più leggibili)
# - Compattazione minima solo su 7 missioni che sforavano
# - Frontespizio, introduzione con “Missione di Crescita Personale” una tantum
# - 13 classi × 10 missioni
# - Modificatori d12, Bonus di Classe, Oggetti utili, Stat-mod
# - Appendice B (modificatori) e Appendice C (catalogo oggetti)
# - Sfondo pergamena + footer professionale (mese/anno e © Sergio Sergnese)
# - Output con timestamp + auto-apertura su Windows

import os, sys
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

print(f"[INFO] Script: {__file__}")
print(f"[INFO] Working dir: {os.getcwd()}")

# Output: percorso assoluto + timestamp
OUTPUT_DIR = os.path.abspath(os.path.dirname(__file__))
PDF_FILENAME = os.path.join(OUTPUT_DIR, f"Manuale_Attivita_DnD_Lv7-10_A4_{datetime.now():%Y%m%d_%H%M%S}.pdf")

# ------------------ Font opzionali ------------------
FONTS = {
    "Cinzel-Regular": "fonts/Cinzel-Regular.ttf",
    "Cinzel-Bold": "fonts/Cinzel-Bold.ttf",
    "IMFellEnglish-Regular": "fonts/IMFellEnglish-Regular.ttf",
    "IMFellEnglishSC-Regular": "fonts/IMFellEnglishSC-Regular.ttf",
}
def try_register_fonts():
    registered = {}
    for name, path in FONTS.items():
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                registered[name] = True
            except Exception:
                pass
    return registered
REGISTERED = try_register_fonts()

HEAD_FONT = "Times-Bold"
BODY_FONT = "Times-Roman"
if REGISTERED.get("Cinzel-Bold") and REGISTERED.get("Cinzel-Regular"):
    HEAD_FONT = "Cinzel-Bold"; BODY_FONT = "Cinzel-Regular"
elif REGISTERED.get("IMFellEnglishSC-Regular") and REGISTERED.get("IMFellEnglish-Regular"):
    HEAD_FONT = "IMFellEnglishSC-Regular"; BODY_FONT = "IMFellEnglish-Regular"

# ------------------ Colori / Sfondo ------------------
PARCHMENT = colors.HexColor("#f2e6c9")
RULE_LIGHT = colors.HexColor("#b99e6a")
RULE_DARK  = colors.HexColor("#7c6440")

def draw_background(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PARCHMENT)
    canvas.rect(0, 0, doc.pagesize[0], doc.pagesize[1], stroke=0, fill=1)
    # bordo
    margin = 1.1*cm
    canvas.setStrokeColor(RULE_DARK)
    canvas.setLineWidth(1)
    canvas.rect(margin/2, margin/2, doc.pagesize[0]-margin, doc.pagesize[1]-margin, stroke=1, fill=0)
    canvas.restoreState()

# ------------------ Footer professionale ------------------
from reportlab.lib import colors as _c

def footer(canvas, doc):
    canvas.saveState()
    month_year = datetime.now().strftime("%B %Y")  # es. "October 2025" (in italiano dipende dal sistema)
    text = f"Manuale delle Attività di Downtime — © Sergio Sergnese • {month_year}"
    canvas.setFont("Helvetica-Oblique", 8)
    canvas.setFillColor(_c.grey)
    w, h = doc.pagesize
    canvas.drawCentredString(w/2.0, 22, text)                 # testo centrato
    canvas.drawRightString(w - 25, 22, f"Pag. {doc.page}")    # numero pagina a destra
    canvas.restoreState()

def first_page(canvas, doc):
    draw_background(canvas, doc)
    footer(canvas, doc)

def later_pages(canvas, doc):
    draw_background(canvas, doc)
    footer(canvas, doc)

# ------------------ Ricompense / CD / Fallimenti ------------------
REWARDS = {
    "Facile":    {"mo": "200-350 mo",   "xp": "250-400 XP",   "bonus": ""},
    "Media":     {"mo": "450-650 mo",   "xp": "500-750 XP",   "bonus": ""},
    "Difficile": {"mo": "800-1000 mo",  "xp": "900-1200 XP",  "bonus": "possibile oggetto minore"},
}
CD = {"Facile": 14, "Media": 16, "Difficile": 18}
FAILURES = {
    "piccola_ferita": "Piccola ferita: -5 PF fino a cura o riposo lungo.",
    "ferita_grave":   "Ferita grave: -10 PF e malus lieve (es. svantaggio a 1 tipo di tiro) per 1 sessione o finché curato.",
    "menomazione":    "Menomazione temporanea: -15 PF e -2 a una caratteristica fino a riposo lungo + cura.",
    "reputazione":    "Scandalo/reputazione: svantaggio a prove sociali per 1 sessione.",
    "debito":         "Debito/penale: -100 mo o oggetto danneggiato.",
}

# ------------------ Dataset classi/attività (13 classi x 10) ------------------
CLASSES = {
    "Guerriero": [
        ("Duello d'Onore","Sfidi avversari rispettati in contesti regolamentati.","Forza (Atletica) o Destrezza (Acrobazia)","3-4 giorni"),
        ("Scorta Elite","Proteggi persone o carichi di alto valore in aree rischiose.","Saggezza (Percezione) o Forza (Atletica)","4-6 giorni"),
        ("Torneo d'Armi","Partecipi a gare ufficiali con montepremi e fama.","Forza (Atletica)","2-3 giorni"),
        ("Addestramento Milizia","Alleni reclute e veterani a tecniche avanzate.","Carisma (Intimidire) o Saggezza (Percezione)","5-7 giorni"),
        ("Difesa di Avamposto","Presidi un punto strategico contro razzie.","Saggezza (Percezione)","3-5 giorni"),
        ("Caccia alle Taglie","Localizzi e catturi bersagli ricercati.","Saggezza (Sopravvivenza) o Destrezza (Furtività)","4-6 giorni"),
        ("Guardia Personale","Proteggi un VIP durante trattative delicate.","Saggezza (Percezione)","3-5 giorni"),
        ("Assalto Mirato","Intervento rapido contro minaccia definita.","Destrezza (Furtività) o Forza (Atletica)","2-4 giorni"),
        ("Consulenza Tattica","Piani di battaglia, formazioni, addestramento ufficiali.","Intelligenza (Storia) o Saggezza (Percezione)","3-5 giorni"),
        ("Maestro d'Armi Itinerante","Dimostrazioni e tarature di armi esotiche per casate e guardie.","Intelligenza (Storia) o Destrezza (Strumenti da Fabbro)","3-4 giorni"),
    ],
    "Barbaro": [
        ("Caccia al Mostro","Elimini una creatura che minaccia le comunità.","Saggezza (Sopravvivenza) o Forza (Atletica)","3-5 giorni"),
        ("Prove di Forza","Competizioni fisiche pubbliche retribuite.","Forza (Atletica)","1-2 giorni"),
        ("Guardia di Frontiera","Pattugli e difendi aree selvagge.","Saggezza (Percezione)","4-6 giorni"),
        ("Scorta Selvaggia","Guida viaggiatori attraverso territori ostili.","Saggezza (Sopravvivenza)","4-6 giorni"),
        ("Risse Regolamentate","Scontri non letali per intrattenimento.","Forza (Atletica)","1-2 giorni"),
        ("Battuta di Caccia","Porti risorse e pelli di valore alla comunità.","Saggezza (Sopravvivenza)","2-4 giorni"),
        ("Esplorazione Ostile","Accedi a luoghi pericolosi per mappatura o recupero.","Saggezza (Sopravvivenza)","3-5 giorni"),
        ("Difesa del Villaggio","Respingi razzie o minacce locali.","Saggezza (Percezione)","2-4 giorni"),
        ("Lavori di Forza Bruta","Trasporti, costruzioni, demolizioni su commissione.","Forza (Atletica)","2-3 giorni"),
        ("Corsa del Corriere Tribale","Attraversi territori ostili per recapitare messaggi o pacchi urgenti.","Saggezza (Sopravvivenza) o Costituzione (Atletica)","2-3 giorni"),
    ],
    "Paladino": [
        ("Missione di Protezione","Difendi innocenti o beni sacri in pericolo.","Carisma (Intimidire) o Saggezza (Percezione)","3-5 giorni"),
        ("Caccia al Male","Individua e sradica culti o criminali.","Saggezza (Intuizione) o Carisma (Intimidire)","4-6 giorni"),
        ("Giuramento Difeso","Provi la tua fede compiendo un atto emblematico.","Saggezza (Religione)","3-4 giorni"),
        ("Scorta di Reliquiario","Trasferisci oggetti sacri in sicurezza.","Saggezza (Percezione)","3-5 giorni"),
        ("Mediazione Sacra","Risolvi dispute religiose con autorità.","Carisma (Persuasione)","2-4 giorni"),
        ("Difesa del Tempio","Proteggi un santuario da profanazioni.","Saggezza (Percezione)","3-5 giorni"),
        ("Patrocinio Giudiziario","Garantisci l'onorabilità in processi.","Carisma (Persuasione)","2-3 giorni"),
        ("Duello di Fede","Scontro rituale per questioni d'onore.","Forza (Atletica)","2-3 giorni"),
        ("Pellegrinaggio Armato","Viaggio sacro in zona pericolosa.","Saggezza (Sopravvivenza)","4-6 giorni"),
        ("Riconciliazione Giurata","Negozia tregue vincolate tra fazioni nemiche sotto giuramento sacro.","Carisma (Persuasione) o Saggezza (Religione)","3-4 giorni"),
    ],
    "Ladro": [
        ("Furto Mirato","Recuperi un oggetto preciso con discrezione.","Destrezza (Furtività) o Destrezza (Rapidità di Mano)","2-4 giorni"),
        ("Spionaggio","Raccogli informazioni vitali per un committente.","Destrezza (Furtività) o Saggezza (Percezione)","3-5 giorni"),
        ("Scasso su Commissione","Apri serrature e casseforti.","Destrezza (Strumenti da Scasso)","1-2 giorni"),
        ("Contrabbando","Trasporti merce sensibile senza farti notare.","Destrezza (Furtività)","3-5 giorni"),
        ("Sorveglianza","Segui bersagli e annoti abitudini.","Saggezza (Percezione)","2-4 giorni"),
        ("Truffa Controllata","Metti in atto raggiri a basso rischio.","Carisma (Inganno)","2-3 giorni"),
        ("Recupero Refurtiva","Rintracci beni rubati e li riporti.","Saggezza (Sopravvivenza)","3-5 giorni"),
        ("Infiltrazione","Entri in luoghi proibiti.","Destrezza (Furtività)","2-4 giorni"),
        ("Sabotaggio Pulito","Disattivi meccanismi o logistica avversaria.","Destrezza (Strumenti da Scasso)","2-3 giorni"),
        ("Pulizia delle Tracce","Elimini prove e piste dopo operazioni delicate.","Intelligenza (Investigazione) o Destrezza (Furtività)","1-2 giorni"),
    ],
    "Ranger": [
        ("Caccia ai Predatori","Proteggi campagne da bestie aggressive.","Saggezza (Sopravvivenza)","2-4 giorni"),
        ("Tracciamento Dispersi","Ritrovi persone o creature scomparse.","Saggezza (Sopravvivenza)","2-4 giorni"),
        ("Scorta nella Natura","Guida carovane o pellegrini tra i sentieri.","Saggezza (Sopravvivenza)","3-5 giorni"),
        ("Mappatura Selvaggia","Esplori e tracci nuove rotte.","Intelligenza (Natura)","3-5 giorni"),
        ("Erboristeria Rara","Raccogli ingredienti per pozioni o veleni.","Intelligenza (Natura)","2-3 giorni"),
        ("Addestramento Animali","Alleni bestie da compagnia o da guardia.","Saggezza (Addestrare Animali)","3-5 giorni"),
        ("Pattuglia dei Boschi","Sorvegli vaste aree contro bracconieri.","Saggezza (Percezione)","3-4 giorni"),
        ("Trappolaggio","Posi e gestisci trappole efficaci.","Intelligenza (Natura) o Destrezza (Furtività)","2-3 giorni"),
        ("Grande Pesca","Pesca su larga scala per rifornire mercati.","Saggezza (Sopravvivenza)","2-3 giorni"),
        ("Allestimento Postazioni di Vedetta","Capanni, segnali e trappole d’allerta su una frontiera.","Intelligenza (Natura) o Saggezza (Sopravvivenza)","3-4 giorni"),
    ],
    "Monaco": [
        ("Torneo Arti Marziali","Sfide tecniche e disciplinate in pubblico.","Destrezza (Acrobazia) o Forza (Atletica)","2-3 giorni"),
        ("Meditazione Guidata","Ritiri spirituali per nobili o mercanti.","Saggezza (Intuizione)","3-4 giorni"),
        ("Guardia Silenziosa","Sorveglianza discreta di luoghi o persone.","Saggezza (Percezione)","3-4 giorni"),
        ("Scorta Discreta","Accompagnamento sobrio in ambienti cittadini.","Destrezza (Furtività)","3-4 giorni"),
        ("Addestramento Disciplina","Istruisci allievi alla via del Ki.","Carisma (Persuasione)","4-5 giorni"),
        ("Rituale del Ki","Riequilibrio energetico di persone o luoghi.","Saggezza (Religione)","2-3 giorni"),
        ("Duello senza Armi","Incontri regolamentati a mani nude.","Destrezza (Acrobazia) o Forza (Atletica)","2-3 giorni"),
        ("Recupero Reliquia Monastica","Oggetti sacri trafugati o dispersi.","Saggezza (Percezione)","3-5 giorni"),
        ("Pacificazione Risse","Plachi conflitti senza sangue.","Carisma (Persuasione)","1-2 giorni"),
        ("Corriere dei Chiostri","Consegni reliquie e missive tra monasteri con discrezione.","Destrezza (Acrobazia) o Saggezza (Percezione)","2-3 giorni"),
    ],
    "Bardo": [
        ("Intrattenimento Professionale","Spettacoli in teatri, taverne, corti.","Carisma (Intrattenere)","3-6 giorni"),
        ("Diplomazia / Mediazione","Risolvi dispute con parole e fascino.","Carisma (Persuasione)","2-4 giorni"),
        ("Spionaggio Sociale","Raccogli segreti nelle corti o locande.","Carisma (Inganno) o Saggezza (Percezione)","3-5 giorni"),
        ("Composizione su Commissione","Canti/poemi celebrativi o propaganda.","Intelligenza (Storia) o Carisma (Intrattenere)","3-5 giorni"),
        ("Lezioni Private","Insegni musica, eloquenza o recitazione.","Carisma (Persuasione)","3-4 giorni"),
        ("Organizzazione Evento","Metti in piedi un festival o spettacolo.","Intelligenza (Storia) o Saggezza (Percezione)","4-6 giorni"),
        ("Satira Politica","Performance pungenti ad alto rischio.","Carisma (Intrattenere)","2-3 giorni"),
        ("Narratore Storico","Racconti epici in taverne e piazze.","Carisma (Intrattenere)","2-3 giorni"),
        ("Jingle Mercantile","Componi slogan e musiche per mercanti.","Carisma (Intrattenere)","2-3 giorni"),
        ("Impresario Itinerante","Organizzi tournée, scritture e contratti per altri artisti.","Carisma (Persuasione) o Intelligenza (Storia)","3-5 giorni"),
    ],
    "Chierico": [
        ("Guarigioni e Benedizioni","Curi i malati e benedici la comunità.","Saggezza (Medicina) o Saggezza (Religione)","3-5 giorni"),
        ("Missione di Purificazione","Ripulisci luoghi corrotti o infestati.","Saggezza (Religione) o Carisma (Intimidire)","3-5 giorni"),
        ("Consulenza Spirituale","Ascolto, guida morale e spirituale.","Carisma (Persuasione)","2-4 giorni"),
        ("Riti Funebri","Cerimonie dignitose e confortanti.","Saggezza (Religione)","2-3 giorni"),
        ("Protezione Pellegrini","Scorte sacre verso santuari.","Saggezza (Percezione)","3-5 giorni"),
        ("Disputa Dottrinale","Confronti teologici ufficiali.","Intelligenza (Religione) o Carisma (Persuasione)","2-3 giorni"),
        ("Recupero Reliquia","Ritrovi oggetti sacri perduti.","Saggezza (Percezione)","3-5 giorni"),
        ("Difesa del Tempio","Proteggi il culto da attacchi o furti.","Saggezza (Percezione)","3-5 giorni"),
        ("Carità Organizzata","Distribuisci risorse con trasparenza.","Intelligenza (Storia) o Saggezza (Intuizione)","3-4 giorni"),
        ("Missione Umanitaria","Soccorri comunità colpite da calamità con logistica e cure.","Saggezza (Medicina) o Intelligenza (Religione)","3-6 giorni"),
    ],
    "Druido": [
        ("Risanamento Area","Purifichi siti naturali compromessi.","Intelligenza (Natura) o Saggezza (Religione)","3-5 giorni"),
        ("Cura per la Comunità","Erbe e magie per la salute pubblica.","Saggezza (Medicina)","3-4 giorni"),
        ("Raccolta Piante Rare","Ingredienti preziosi per alchimisti.","Intelligenza (Natura)","2-3 giorni"),
        ("Comunione con la Natura","Meditazione e interpretazione dei segni.","Saggezza (Natura)","2-3 giorni"),
        ("Difesa Bosco Sacro","Allontani minacce da zone protette.","Saggezza (Percezione)","3-4 giorni"),
        ("Migrazione Guidata","Conduci greggi/fauna lungo rotte sicure.","Saggezza (Sopravvivenza)","3-5 giorni"),
        ("Rituale Meteo","Interventi climatici moderati.","Saggezza (Religione) o Intelligenza (Natura)","2-3 giorni"),
        ("Ripristino Fiume/Sorgente","Ripari equilibri idrici e sponde.","Intelligenza (Natura)","3-5 giorni"),
        ("Trattare con Spiriti Naturali","Patti con entità del luogo.","Carisma (Persuasione)","3-4 giorni"),
        ("Ricolonizzazione del Bioma","Reintroduci specie autoctone e ripristini corridoi ecologici.","Intelligenza (Natura) o Saggezza (Sopravvivenza)","4-6 giorni"),
    ],
    "Warlock": [
        ("Negoziazione con Entità Occulte","Tratti con spiriti/demoni/arconti per info o potere.","Carisma (Intimidire o Persuasione)","3-4 giorni"),
        ("Studio di Sigilli Antichi","Decifri rune e sigilli proibiti.","Intelligenza (Arcana)","3-5 giorni"),
        ("Predicazione/Recruiting","Diffondi l'influenza del tuo patto.","Carisma (Persuasione)","2-3 giorni"),
        ("Contatto Spirituale","Evocazioni controllate per informazioni.","Carisma (Intimidire) o Intelligenza (Arcana)","2-3 giorni"),
        ("Sperimentazione di Potere","Testi infusioni occulte.","Intelligenza (Arcana)","2-3 giorni"),
        ("Custodia di Reliquia","Sorvegli oggetti del tuo patrono.","Saggezza (Percezione)","3-4 giorni"),
        ("Intermediazione di Patti","Fai da tramite in accordi pericolosi.","Carisma (Persuasione)","3-4 giorni"),
        ("Indagine su Maledizioni","Identifichi e attenui maledizioni.","Intelligenza (Arcana)","3-4 giorni"),
        ("Oracolo delle Ombre","Visioni e presagi per clienti facoltosi.","Saggezza (Intuizione)","2-3 giorni"),
        ("Sigillo di Contraincantamento","Allestisci ward che ostacolano evocazioni o incanti ostili.","Intelligenza (Arcana) o Carisma (Intimidire)","2-3 giorni"),
    ],
    "Stregone": [
        ("Spettacolo Arcano","Performance di magia innata.","Carisma (Intrattenere)","2-3 giorni"),
        ("Duello tra Stregoni","Sfide controllate di potere.","Carisma (Intimidire) o Destrezza (Acrobazia)","2-3 giorni"),
        ("Sperimentazione del Potere","Nuove combinazioni e metamagia.","Intelligenza (Arcana)","2-3 giorni"),
        ("Infusione Energetica","Condividi energia con oggetti o persone.","Intelligenza (Arcana)","2-3 giorni"),
        ("Consulenza Magia Selvaggia","Mitiga rischi di instabilità altrui.","Intelligenza (Arcana)","2-3 giorni"),
        ("Barriera Cittadina","Sostieni difese magiche urbane.","Intelligenza (Arcana)","3-4 giorni"),
        ("Illusione Pubblicitaria","Ingaggi scenografici per mercanti.","Carisma (Intrattenere)","2-3 giorni"),
        ("Scorta Anti-Magia","Proteggi da maghi ostili durante viaggi.","Saggezza (Percezione)","3-4 giorni"),
        ("Ricerca sulla Scaturigine","Indaghi le origini del tuo potere.","Intelligenza (Arcana)","3-4 giorni"),
        ("Bonifica di Fenditura Selvamagica","Stabilizzi hotspot di magia selvaggia che minaccia la città.","Intelligenza (Arcana) o Saggezza (Percezione)","3-4 giorni"),
    ],
    "Mago": [
        ("Ricerca su Incantesimo","Ricostruisci o migliori una formula.","Intelligenza (Arcana)","3-5 giorni"),
        ("Identificazione Magica","Servizi di identificazione e consulenza.","Intelligenza (Arcana)","2-3 giorni"),
        ("Creazione Pergamene","Scrivi pergamene da vendere o usare.","Intelligenza (Arcana)","3-4 giorni"),
        ("Studio Creature Magiche","Analisi di essenze e anatomia arcana.","Intelligenza (Arcana) o Intelligenza (Natura)","3-4 giorni"),
        ("Insegnamento Accademico","Lezioni in torri o università.","Carisma (Persuasione)","2-3 giorni"),
        ("Rituale di Protezione","Sigilli e barriere per committenti.","Intelligenza (Arcana)","3-4 giorni"),
        ("Traduzione Grimori","Decifri testi antichi e cifrati.","Intelligenza (Arcana)","3-4 giorni"),
        ("Cartografia Arcana","Mappature di zone magiche instabili.","Intelligenza (Arcana)","3-4 giorni"),
        ("Esperimenti Alchemici","Pozioni e reagenti su commissione.","Intelligenza (Arcana)","3-4 giorni"),
        ("Archivio Itinerante","Metti in sicurezza, cataloga e trascrivi tomi in biblioteche mobili.","Intelligenza (Arcana) o Intelligenza (Storia)","3-5 giorni"),
    ],
    "Artificiere": [
        ("Modifica Arcano-Meccanica","Potenzi o converti congegni magici/tecnici.","Intelligenza (Strumenti da Artigiano) o Intelligenza (Arcana)","2-4 giorni"),
        ("Riparazioni di Precisione","Restauri fini e calibrazioni complesse.","Intelligenza (Strumenti da Artigiano)","2-3 giorni"),
        ("Prototipo di Gadget","Sviluppi un nuovo strumento sperimentale.","Intelligenza (Strumenti da Artigiano)","3-4 giorni"),
        ("Munizioni Speciali","Progetti cariche o dardi migliorati.","Intelligenza (Strumenti da Artigiano)","2-3 giorni"),
        ("Torretta Sentinella","Installa una difesa autonoma temporanea.","Intelligenza (Strumenti da Artigiano)","3-4 giorni"),
        ("Ricognitore Famiglio","Costruisci un piccolo drone/servitore.","Intelligenza (Strumenti da Artigiano)","3-4 giorni"),
        ("Sicurezza Runica","Sigilli e serrature arcano-meccaniche.","Intelligenza (Arcana)","2-3 giorni"),
        ("Generatore Portatile","Alimentazione magi-meccanica in campo.","Intelligenza (Strumenti da Artigiano)","3-4 giorni"),
        ("Veicolo Leggero","Prototipo di mezzo rapido.","Intelligenza (Strumenti da Artigiano)","4-6 giorni"),
        ("Fiera delle Invenzioni","Dimostri prototipi e firmi contratti con gilde.","Intelligenza (Strumenti da Artigiano) o Carisma (Persuasione)","3-4 giorni"),
    ],
}

# ------------------ Immagini per classe (opzionali) ------------------
CLASS_IMAGES = {
    "Guerriero": "img/guerriero.jpg",
    "Barbaro": "img/barbaro.jpg",
    "Paladino": "img/paladino.jpg",
    "Ladro": "img/ladro.jpg",
    "Ranger": "img/ranger.jpg",
    "Monaco": "img/monaco.jpg",
    "Bardo": "img/bardo.jpg",
    "Chierico": "img/chierico.jpg",
    "Druido": "img/druido.jpg",
    "Warlock": "img/warlock.jpg",
    "Stregone": "img/stregone.jpg",
    "Mago": "img/mago.jpg",
    "Artificiere": "img/artificiere.jpg",
}

# ------------------ STILI ------------------
styles = getSampleStyleSheet()

# Frontespizio / titoli
styles.add(ParagraphStyle(name="TitleCenter", parent=styles["Title"], alignment=1,
                          fontName=HEAD_FONT, fontSize=30, leading=34,
                          textColor=RULE_DARK, spaceAfter=10))
styles.add(ParagraphStyle(name="Subtitle", parent=styles["Normal"], alignment=1,
                          fontName=BODY_FONT, fontSize=13, leading=17, textColor=RULE_DARK))
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], alignment=1,
                          fontName=HEAD_FONT, fontSize=36, leading=40,
                          textColor=RULE_DARK, spaceAfter=12))

# Stili GENERALI (v3) ripristinati
styles.add(ParagraphStyle(name="H1", parent=styles["Heading1"], fontName=HEAD_FONT,
                          fontSize=14.5, leading=18, textColor=RULE_DARK, spaceAfter=6))
styles.add(ParagraphStyle(name="H2", parent=styles["Heading2"], fontName=HEAD_FONT,
                          fontSize=12.2, leading=15, textColor=RULE_DARK, spaceAfter=4))
styles.add(ParagraphStyle(name="H3", parent=styles["Heading3"], fontName=HEAD_FONT,
                          fontSize=10.6, leading=13, textColor=RULE_DARK, spaceBefore=4, spaceAfter=3))
styles.add(ParagraphStyle(name="Body", parent=styles["Normal"], fontName=BODY_FONT,
                          fontSize=10.2, leading=13.2, textColor=colors.black))
styles.add(ParagraphStyle(name="Small", parent=styles["Normal"], fontName=BODY_FONT,
                          fontSize=8.7, leading=11.2, textColor=RULE_DARK))
styles.add(ParagraphStyle(name="Tiny", parent=styles["Normal"], fontName=BODY_FONT,
                          fontSize=8.0, leading=10.0, textColor=RULE_DARK))

# Tabelle (v3) ripristinate
styles.add(ParagraphStyle(name="TblHead", parent=styles["Normal"], fontName=HEAD_FONT,
                          fontSize=9.2, leading=11.2, textColor=colors.black))
styles.add(ParagraphStyle(name="TblBody", parent=styles["Normal"], fontName=BODY_FONT,
                          fontSize=8.6, leading=10.8, textColor=colors.black))
styles.add(ParagraphStyle(name="TblBodySmall", parent=styles["Normal"], fontName=BODY_FONT,
                          fontSize=8.2, leading=10.4, textColor=colors.black))

# Varianti COMPATTE (solo per 7 missioni specifiche)
styles.add(ParagraphStyle(name="H2_compact", parent=styles["H2"], fontSize=12.0, leading=14.6))
styles.add(ParagraphStyle(name="Body_compact", parent=styles["Body"], fontSize=10.0, leading=12.8))
styles.add(ParagraphStyle(name="Small_compact", parent=styles["Small"], fontSize=8.5, leading=10.8))
styles.add(ParagraphStyle(name="TblBodyTiny", parent=styles["TblBodySmall"], fontSize=7.9, leading=9.8))

# ------------------ Helpers immagini copertina ------------------
def scaled_center_image(path, max_w, max_h):
    if not (path and os.path.exists(path)):
        return None
    im = Image(path)
    iw, ih = im.imageWidth, im.imageHeight
    if iw == 0 or ih == 0:
        return None
    scale = min(max_w / iw, max_h / ih)
    scale = min(scale, 1.0)
    im.drawWidth  = iw * scale
    im.drawHeight = ih * scale
    im.hAlign = "CENTER"
    return im

def add_class_cover(doc, story, cls_name):
    title = Paragraph(cls_name, styles["CoverTitle"])
    spacer = Spacer(1, 0.25*cm)
    img_path = CLASS_IMAGES.get(cls_name, None)
    reserved = 3.0*cm
    max_h = max(1*cm, doc.height - reserved)
    im = scaled_center_image(img_path, doc.width, max_h)
    if im:
        story.append(KeepTogether([title, spacer, im]))
    else:
        story.append(KeepTogether([
            title, spacer,
            Paragraph("(Aggiungi un'immagine in ./img per questa classe)", styles["Small"])
        ]))
    story.append(PageBreak())

# ------------------ Helpers tabelle (supporto compact) ------------------
def make_table(doc, rows, compact=False):
    pdata = []
    for r_i, row in enumerate(rows):
        p_row = []
        for c_i, cell in enumerate(row):
            style = styles["TblHead"] if r_i == 0 else styles["TblBody"]
            if r_i != 0 and c_i in (2, 3):
                style = styles["TblBodySmall"]
            p_row.append(Paragraph(str(cell), style))
        pdata.append(p_row)

    total = doc.width
    w_diff = 0.16 * total
    w_cd   = 0.08 * total
    w_rest = total - (w_diff + w_cd)
    w_reward = w_rest * 0.50
    w_fail   = w_rest * 0.50

    pad = 1.0 if compact else 1.5
    grid = 0.35 if compact else 0.45

    tbl = Table(pdata, colWidths=[w_diff, w_cd, w_reward, w_fail], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#f6efe0")),
        ("GRID", (0,0), (-1,-1), grid, RULE_LIGHT),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), pad),
        ("RIGHTPADDING", (0,0), (-1,-1), pad),
        ("TOPPADDING", (0,0), (-1,-1), pad),
        ("BOTTOMPADDING", (0,0), (-1,-1), pad),
        ("WORDWRAP", (0,0), (-1,-1), "CJK"),
    ]))
    return tbl

def make_mods_table(doc, rows, compact=False):
    pdata = []
    for r_i, row in enumerate(rows):
        p_row = []
        for c_i, cell in enumerate(row):
            if r_i == 0:
                style = styles["TblHead"]
            else:
                if c_i == 3 and compact:
                    style = styles["TblBodyTiny"]
                else:
                    style = styles["TblBody"]
            p_row.append(Paragraph(str(cell), style))
        pdata.append(p_row)

    total = doc.width
    w_roll  = 0.11 * total
    w_fact  = 0.37 * total
    w_mod   = 0.11 * total
    w_note  = total - (w_roll + w_fact + w_mod)

    pad = 1.0 if compact else 1.5
    grid = 0.35 if compact else 0.45

    tbl = Table(pdata, colWidths=[w_roll, w_fact, w_mod, w_note], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#efe6d1")),
        ("GRID", (0,0), (-1,-1), grid, RULE_LIGHT),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), pad),
        ("RIGHTPADDING", (0,0), (-1,-1), pad),
        ("TOPPADDING", (0,0), (-1,-1), pad),
        ("BOTTOMPADDING", (0,0), (-1,-1), pad),
        ("WORDWRAP", (0,0), (-1,-1), "CJK"),
    ]))
    return tbl

def make_class_bonus_table(doc, rows, compact=False):
    if not rows:
        return Spacer(1,0.1*cm)
    total = doc.width
    w_cls  = 0.28 * total
    w_vs   = 0.46 * total
    w_mod  = total - (w_cls + w_vs)
    pdata = [[Paragraph(str(c), styles["TblHead"]) for c in rows[0]]]
    for r in rows[1:]:
        pdata.append([Paragraph(str(c), styles["TblBody"]) for c in r])
    pad = 1.0 if compact else 1.5
    grid = 0.35 if compact else 0.45
    tbl = Table(pdata, colWidths=[w_cls, w_vs, w_mod], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#eadfca")),
        ("GRID", (0,0), (-1,-1), grid, RULE_LIGHT),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), pad),
        ("RIGHTPADDING", (0,0), (-1,-1), pad),
        ("TOPPADDING", (0,0), (-1,-1), pad),
        ("BOTTOMPADDING", (0,0), (-1,-1), pad),
        ("WORDWRAP", (0,0), (-1,-1), "CJK"),
    ]))
    return tbl

def make_items_table(doc, rows, compact=False):
    total = doc.width
    w_item = 0.52 * total
    w_mod  = 0.11 * total
    w_note = total - (w_item + w_mod)
    data = [[Paragraph(str(c), styles["TblHead"]) for c in rows[0]]]
    for r in rows[1:]:
        name, mod, note = r
        name_p = Paragraph(str(name), styles["TblBody"])
        mod_p  = Paragraph(str(mod),  styles["TblBody"])
        note_p = Paragraph(str(note), styles["TblBodyTiny"] if compact else styles["TblBodySmall"])
        data.append([name_p, mod_p, note_p])
    pad = 1.0 if compact else 1.5
    grid = 0.35 if compact else 0.45
    tbl = Table(data, colWidths=[w_item, w_mod, w_note], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#efe6d1")),
        ("GRID", (0,0), (-1,-1), grid, RULE_LIGHT),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), pad),
        ("RIGHTPADDING", (0,0), (-1,-1), pad),
        ("TOPPADDING", (0,0), (-1,-1), pad),
        ("BOTTOMPADDING", (0,0), (-1,-1), pad),
        ("WORDWRAP", (0,0), (-1,-1), "CJK"),
    ]))
    return tbl

def make_catalog_table(doc, rows):
    total = doc.width
    w_name = 0.28 * total
    w_rar  = 0.12 * total
    w_cost = 0.12 * total
    w_desc = total - (w_name + w_rar + w_cost)
    tbl = Table([[Paragraph(str(c), styles["TblHead"]) for c in rows[0]]] +
                [[Paragraph(str(c), styles["TblBodySmall"]) if i==3 else Paragraph(str(c), styles["TblBody"])
                  for i,c in enumerate(r)] for r in rows[1:]],
                colWidths=[w_name, w_rar, w_cost, w_desc], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#eadfca")),
        ("GRID", (0,0), (-1,-1), 0.45, RULE_LIGHT),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 1.5),
        ("RIGHTPADDING", (0,0), (-1,-1), 1.5),
        ("TOPPADDING", (0,0), (-1,-1), 1.5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 1.5),
        ("WORDWRAP", (0,0), (-1,-1), "CJK"),
    ]))
    return tbl

# ------------------ Categorizzazione attività + Modificatori d12 ------------------
def classify_activity(title: str, desc: str, cls_name: str):
    t = (title + " " + desc + " " + cls_name).lower()
    if any(k in t for k in ["caccia", "predator", "taglie", "tracciamento", "mostro", "male"]):
        return "caccia"
    if any(k in t for k in ["negoziazion", "mediazion", "diplomaz", "intermediazione", "patrocinio", "disputa", "satira", "consulenza"]):
        return "negoziazione"
    if any(k in t for k in ["raccog", "erboristeria", "pesca", "mappatura", "cartografia", "ripristino", "risanamento", "comunione", "migrazione"]):
        return "raccolta"
    if any(k in t for k in ["scorta", "guardia", "difesa", "avamposto", "pattuglia", "protezione", "anti-magia"]):
        return "scorta_difesa"
    if any(k in t for k in ["spionagg", "infiltraz", "sabotagg", "contrabband", "sorveglianza", "furto", "scasso", "assalto mirato"]):
        return "infiltrazione"
    if any(k in t for k in ["torneo", "duello", "prove di forza", "arti marziali"]):
        return "torneo"
    if any(k in t for k in ["prototipo", "riparaz", "munizioni", "torretta", "sicurezza runica", "generatore", "veicolo", "pergamene", "alchemic", "esperimenti", "modifica arcano"]):
        return "artigianato"
    if any(k in t for k in ["rituale", "barriera", "protezione rituale", "sigilli", "oracolo"]):
        return "rituale"
    if any(k in t for k in ["addestramento", "lezioni", "organizzazione evento", "intrattenimento", "narratore", "jingle", "insegnamento"]):
        return "professionale"
    return "generico"

def roll_rows_caccia():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2",  "Bestia/Animale comune", "-1", "Tracce prevedibili; abitudini note."],
        ["3–4",  "Umanoide (banda/briganti)", "+0", "Tattiche semplici; possibili imboscate."],
        ["5",    "Non Morto: Zombie/Scheletro", "+1", "Immunità/malattie minori; instancabili."],
        ["6",    "Non Morto: Spettro/Wight", "+2", "Attacchi energetici; resistenze."],
        ["7",    "Non Morto: Vampiro/Lich", "+3", "Poteri e rigenerazione; terreno controllato."],
        ["8",    "Aberrazione/Mostruosità", "+2", "Biologia insolita; effetti speciali."],
        ["9",    "Immondo minore (Imp/Quasit)", "+1", "Volanti/piccoli; ingannevoli."],
        ["10",   "Immondo medio (Barbed/Hezrou)", "+2", "Resistenze e capacità magiche."],
        ["11",   "Immondo maggiore (Pit Fiend/Balor)", "+3", "Minaccia altissima; a rischio TPK."],
        ["12",   "Drago: Cucciolo +1 / Giovane +2 / Adulto +3 / Antico +4", "+1…+4", "Scegli in base all’età/CR."],
    ]

def roll_rows_negoziazione():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Postura favorevole", "-1", "Relazioni pregresse positive, buon umore."],
        ["3–4", "Postura neutra", "+0", "Affari standard."],
        ["5–6", "Postura ostile", "+2", "Richiede forti garanzie o leva."],
        ["7",   "Imprevisto: testimone ostile", "+2", "Contraddice/scredita in pubblico."],
        ["8",   "Imprevisto: messaggio frainteso", "+1", "Serve chiarire; rischio escalation."],
        ["9",   "Imprevisto: intervento di terzi", "+2", "Rivali che alzano la posta."],
        ["10",  "Vincoli legali/contrattuali", "+1", "Clausole, burocrazia, sigilli."],
        ["11",  "Informazioni riservate a favore", "-1", "Leva informativa significativa."],
        ["12",  "Pegno/regalo simbolico adeguato", "-1", "Migliora il clima; evita corruzione estrema."],
    ]

def roll_rows_raccolta():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Risorsa comune", "-1", "Ampia disponibilità."],
        ["3–4", "Risorsa rara", "+2", "Finestra breve; zone remote."],
        ["5–6", "Incontro ostile (predatori/banditi)", "+2", "Scontri durante la raccolta."],
        ["7–8", "Incontro neutrale (fauna/genti)", "+0", "Ritardi/scambi neutrali."],
        ["9",   "Mappa/guide locali", "-1", "Percorsi ottimizzati."],
        ["10",  "Meteo favorevole", "-1", "Resa migliore."],
        ["11",  "Meteo avverso", "+1", "Visibilità bassa, terreno peggiore."],
        ["12",  "Vincolo di tempo (scadenza)", "+1", "Pressione temporale."],
    ]

def roll_rows_scorta():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Valore del carico/cliente basso", "-1", "Bassa attrattività per rivali."],
        ["3–4", "Valore del carico/cliente alto", "+2", "Attira avversari competenti."],
        ["5",   "Percorso pericoloso", "+1", "Molti punti per imboscate."],
        ["6",   "Supporto aggiuntivo", "-1", "Guardie/milizia a favore."],
        ["7",   "Intelligence su minacce nota", "-1", "Rotte alternative/trappole preparate."],
        ["8",   "Allarme scattato/inseguitori", "+2", "Scontri ripetuti, riposo difficile."],
        ["9",   "Clima/visibilità scarsa", "+1", "Copertura per imboscate."],
        ["10–12", "Evento neutro (dogane, soste, folla)", "+0", "Rallentamenti, piccoli rischi."],
    ]

def roll_rows_infiltrazione():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Sicurezza base", "+0", "Serrature comuni, pattuglie rade."],
        ["3–4", "Sicurezza avanzata", "+2", "Allarmi runici, pattuglie frequenti."],
        ["5",   "Travestimenti/crediti credibili", "-1", "Aiutano l’accesso iniziale."],
        ["6",   "Contromisure note", "-1", "Conosci layout e routine."],
        ["7–8", "Sorveglianza attenta/allerta alta", "+2", "Ricerca intrusi in corso."],
        ["9–10","Rumore/caos ambientale", "-1", "Folla/lavori mascherano il passaggio."],
        ["11–12","Spazio ristretto/magico", "+1", "Movimenti difficili; trappole mistiche."],
    ]

def roll_rows_torneo():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Avversario di rango simile", "+0", "Match equilibrato."],
        ["3–4", "Avversario superiore", "+2", "Tecniche migliori/risorse extra."],
        ["5–6", "Regole a tuo favore", "-1", "Armi familiari/ambiente noto."],
        ["7",   "Regole che ti penalizzano", "+1", "Armi imposte/limitazioni."],
        ["8",   "Pubblico favorevole", "-1", "Morale alto; distrazioni altrui."],
        ["9–10","Affaticamento/pochi riposi", "+1", "Più incontri ravvicinati."],
        ["11–12","Campo neutro/variabile", "+0", "Né vantaggi né svantaggi netti."],
    ]

def roll_rows_artigianato():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Laboratorio attrezzato", "-2", "Banchi, strumenti, assistenza."],
        ["3–4", "Strumenti adeguati", "-1", "Set completi e mantenuti."],
        ["5–6", "Materiali scarsi/instabili", "+2", "Difetti/sprechi, prove ripetute."],
        ["7–8", "Tempo limitato", "+2", "Salti di step, rischio errori."],
        ["9",   "Assistente competente", "-1", "Vantaggio su piccoli step."],
        ["10–11","Ambiente pericoloso", "+1", "Esplosivi/magie, procedure caute."],
        ["12",  "Ispirazione/intuizione", "-1", "Insight che semplifica un passaggio."],
    ]

def roll_rows_rituale():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Sito consacrato/idoneo", "-1", "Flusso magico favorevole."],
        ["3–4", "Componenti rari presenti", "-1", "Migliorano la resa del rito."],
        ["5–6", "Disturbi planari", "+2", "Interferenze/instabilità del velo."],
        ["7–8", "Partecipanti non allineati", "+1", "Risonanza incoerente."],
        ["9–10","Cerchio protettivo/warding", "-1", "Riduce interferenze esterne."],
        ["11–12","Tempo astrale sfavorevole", "+1", "Allineamenti avversi."],
    ]

def roll_rows_professionale():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Allievi motivati/pubblico ricettivo", "-1", "Apprendimento rapido."],
        ["3–4", "Committente esigente", "+1", "Standard elevati, revisioni."],
        ["5–6", "Spazi/attrezzature idonei", "-1", "Riduce errori/logistica."],
        ["7–8", "Calendario denso (poco riposo)", "+1", "Calano concentrazione/voce."],
        ["9–10","Promozione riuscita", "-1", "Più paga/pubblico/ingaggi."],
        ["11–12","Interferenze esterne", "+1", "Rumori, politica, rivali."],
    ]

def roll_rows_generico():
    return [
        ["Tiro (d12)", "Fattore", "Mod CD", "Nota"],
        ["1–2", "Informazioni/risorse a favore", "-1", "Preparazione accurata."],
        ["3–4", "Ambiente avverso", "+1", "Meteo, buio, folla ostile."],
        ["5–6", "Aiuto qualificato", "-1", "Divide compiti critici."],
        ["7–8", "Tempo ristretto", "+1", "Scorciatoie e rischi."],
        ["9–10","Vincolo morale/legale", "+1", "Limitazioni operative."],
        ["11–12","Contingenza prevista", "-1", "Piano B già pronto."],
    ]

def modifiers_rows(category: str):
    return {
        "caccia": roll_rows_caccia(),
        "negoziazione": roll_rows_negoziazione(),
        "raccolta": roll_rows_raccolta(),
        "scorta_difesa": roll_rows_scorta(),
        "infiltrazione": roll_rows_infiltrazione(),
        "torneo": roll_rows_torneo(),
        "artigianato": roll_rows_artigianato(),
        "rituale": roll_rows_rituale(),
        "professionale": roll_rows_professionale(),
        "generico": roll_rows_generico(),
    }.get(category, roll_rows_generico())

# ------------------ Bonus/Malus di Classe ------------------
CLASS_BONUS_MAP = {
    "Paladino": [
        ("Vs Non Morti o Immondi", "-1", "Addestramento sacro, aura e voti."),
        ("Rituali sacri/luoghi consacrati", "-1", "Simboli e autorità religiosa."),
    ],
    "Ranger": [
        ("Vs Bestie/Predatori o in Natura", "-1", "Piste, erbe, tattiche ambientali."),
        ("Tracciamento/Inseguimento", "-1", "Esperienza sul campo."),
    ],
    "Barbaro": [
        ("Vs Giganti/Mostri grandi", "-1", "Ferocia, resistenza fisica."),
        ("Prove di forza e resistenza", "-1", "Atletica superiore."),
    ],
    "Chierico": [
        ("Vs Non Morti", "-1", "Conoscenza e canali sacri."),
        ("Rituali/benedizioni", "-1", "Liturgie, reliquie."),
    ],
    "Druido": [
        ("Vs Bestie/Piante/Fey", "-1", "Affinità naturale."),
        ("Raccolta/rituali naturali", "-1", "Erboristeria e comunione."),
    ],
    "Warlock": [
        ("Negoziazioni con Immondi/entità", "-1", "Patti, linguaggi occulti."),
        ("Maledizioni e sigilli", "-1", "Competenza arcana focalizzata."),
    ],
    "Mago": [
        ("Vs Aberrazioni/Mostruosità", "-1", "Erudizione arcana."),
        ("Rituali complessi/ricerche", "-1", "Metodi e formule."),
    ],
    "Stregone": [
        ("Duelli arcani e potere grezzo", "-1", "Metamagia/innato."),
        ("Illusioni/spettacolo", "-1", "Carisma scenico."),
    ],
    "Artificiere": [
        ("Vs Costrutti/Trappole meccaniche", "-1", "Conoscenza tecnica."),
        ("Artigianato/ingegneria", "-2", "Laboratorio e strumenti adeguati."),
    ],
    "Guerriero": [
        ("Duelli/tornei", "-1", "Tecnica marziale."),
        ("Scorta/difesa in campo aperto", "-1", "Tattiche difensive."),
    ],
    "Monaco": [
        ("Combattimento senz'armi", "-1", "Ki e disciplina."),
        ("Infiltrazione/sorveglianza silenziosa", "-1", "Movimenti controllati."),
    ],
    "Ladro": [
        ("Furtività/scasso/infiltrazione", "-2", "Specialista."),
        ("Spionaggio/ricognizione urbana", "-1", "Reti e discrezione."),
    ],
    "Bardo": [
        ("Negoziazioni/diplomazia", "-1", "Eloquenza e fascino."),
        ("Intrattenimento/eventi", "-2", "Maestro di scena."),
    ],
}
def class_bonus_rows(cls_name: str, category: str):
    base = CLASS_BONUS_MAP.get(cls_name, [])
    if not base:
        return []
    rows = [["Classe", "Vs", "Mod"]]
    for vs, mod, _note in base:
        rows.append([cls_name, vs, mod])
    return rows

# ------------------ Oggetti utili sintetici per missione ------------------
def items_rows(category: str):
    header = ["Item (dal catalogo)", "Mod CD", "Nota"]
    if category == "caccia":
        rows = [
            header,
            ["Bracciali dell’Arceria", "-1", "+danni a distanza; mira migliore."],
            ["Occhi d’Aquila", "-1", "Vantaggio Percezione a vista."],
            ["Faretra Efficiente", "-1", "Gestione munizioni perfetta."],
            ["Stivali di Velocità", "-1", "Mobilità per inseguimenti."],
            ["Scudo del Sentinella", "-1", "Iniziativa/Percezione alte."],
            ["Uccisore di Draghi", "-2", "Vs draghi."],
            ["Lama del Sole", "-2", "Vs non morti."],
            ["Spada Lingua di Fiamma", "-1", "Pressione offensiva."],
        ]
    elif category == "negoziazione":
        rows = [
            header,
            ["Elmo delle Lingue", "-2", "Comprensione/lettura lingue."],
            ["Elmo della Telepatia", "-1", "Lettura pensieri."],
            ["Bastone del Fascino", "-2", "Incanti di charme."],
            ["Pietre Messaggere", "-1", "Coordinazione del team."],
            ["Mantello / Anello di Protezione", "-1", "Tenuta ai TS, fiducia."],
        ]
    elif category == "raccolta":
        rows = [
            header,
            ["Stivali delle Terre Invernali", "-1", "Neve/ghiaccio non ostacolano."],
            ["Decanter dell’Acqua Infinita", "-1", "Logistica idrica."],
            ["Corda Arrampicante", "-1", "Accesso a scarpate/dirupi."],
            ["Borsa Conservante", "-1", "Trasporto carichi."],
            ["Occhi d’Aquila", "-1", "Individuare risorse a distanza."],
            ["Mantello della Manta", "-1", "Raccolte subacquee."],
        ]
    elif category == "scorta_difesa":
        rows = [
            header,
            ["Cubo di Forza", "-2", "Barriere mobili."],
            ["Mantello dello Sviamento", "-2", "Svantaggio per i nemici."],
            ["Scudo +1 / Armatura +1", "-1", "Difesa generale."],
            ["Scudo del Sentinella", "-1", "Allerta continua."],
            ["Stivali di Velocità", "-1", "Reposizionamento rapido."],
        ]
    elif category == "infiltrazione":
        rows = [
            header,
            ["Cappello del Travestimento", "-2", "Disguise self a volontà."],
            ["Amuleto anti-Localizzazione", "-1", "Sfuggire divinazioni."],
            ["Pantofole da Ragno", "-1", "Pareti/soffitti."],
            ["Corda Arrampicante", "-1", "Ingressi verticali."],
            ["Asta Inamovibile", "-1", "Ancoraggi/pedane."],
            ["Borsa Conservante", "-1", "Trasporto attrezzi/refurtiva."],
        ]
    elif category == "torneo":
        rows = [
            header,
            ["Bracciali della Difesa", "-1", "CA alta senza armatura."],
            ["Mantello/Anello di Protezione", "-1", "+1 CA/TS."],
            ["Stivali di Velocità", "-1", "Più azioni/posizionamento."],
            ["Spada Lingua di Fiamma", "-1", "Pressione offensiva."],
            ["Lama del Sole", "-1", "Vs non morti."],
        ]
    elif category == "artigianato":
        rows = [
            header,
            ["Borsa Conservante", "-1", "Stoccaggio materiali."],
            ["Borsa di Heward", "-1", "Accesso rapido utensili."],
            ["Perla del Potere", "-1", "Slot extra per prove."],
            ["Bacchette di test", "-1", "Fixture controllate."],
        ]
    elif category == "rituale":
        rows = [
            header,
            ["Bastone della Guarigione", "-1", "Supporto curativo."],
            ["Perla del Potere", "-1", "Recupero slot."],
            ["Verga del Patto del Custode", "-1", "Bonus concentrazione."],
            ["Bastone del Serpente", "-1", "Guardiano durante il rito."],
            ["Globo Fluttuante", "-1", "Luce/luce diurna."],
        ]
    elif category == "professionale":
        rows = [
            header,
            ["Globo Fluttuante", "-1", "Luci di scena."],
            ["Bastone del Fascino", "-1", "Coinvolgimento pubblico."],
            ["Mantello/Anello di Protezione", "-1", "Sicurezza on stage."],
            ["Pietre Messaggere", "-1", "Coordinazione troupe."],
            ["Cappello del Travestimento", "-1", "Cambio ruoli/scene."],
        ]
    else:
        rows = [
            header,
            ["Mantello/Anello di Protezione", "-1", "Robustezza generale."],
            ["Borsa Conservante", "-1", "Logistica semplificata."],
            ["Occhi d’Aquila", "-1", "Percezione a distanza."],
        ]
    return rows

# ------------------ APPENDICE C: Catalogo oggetti magici ------------------
ITEMS_CATALOG = [
    ("Bracciali dell’Arceria", "Non Comune", "500 mo", "Tiro con l’arco più preciso, +2 ai danni a distanza."),
    ("Occhi d’Aquila", "Non Comune", "500 mo", "Vantaggio alle prove di Percezione visiva."),
    ("Faretra Efficiente", "Raro", "800 mo", "Contiene frecce illimitate in tre scomparti extra-dimensionali."),
    ("Stivali di Velocità", "Raro", "1.000 mo", "Raddoppiano la velocità e concedono attacchi extra per breve tempo."),
    ("Scudo del Sentinella", "Non Comune", "600 mo", "Iniziativa e Percezione migliorate."),
    ("Uccisore di Draghi", "Molto Raro", "2.500 mo", "Spada che infligge +3d6 danni ai draghi."),
    ("Lama del Sole", "Raro", "1.200 mo", "Spada lunga di luce pura, brucia i non morti."),
    ("Spada Lingua di Fiamma", "Raro", "1.200 mo", "Può essere infiammata per infliggere danni da fuoco."),
    ("Elmo delle Lingue", "Non Comune", "500 mo", "Permette di comprendere e parlare ogni lingua."),
    ("Elmo della Telepatia", "Raro", "1.000 mo", "Consente di leggere i pensieri e comunicare telepaticamente."),
    ("Bastone del Fascino", "Raro", "1.000 mo", "Lancia charme e suggestion più volte al giorno."),
    ("Pietre Messaggere", "Non Comune", "400 mo", "Comunicazione a lunga distanza tra portatori."),
    ("Mantello della Protezione", "Raro", "1.200 mo", "+1 a CA e Tiri Salvezza."),
    ("Anello di Protezione", "Raro", "1.200 mo", "+1 a CA e Tiri Salvezza."),
    ("Stivali delle Terre Invernali", "Non Comune", "600 mo", "Ignora neve, ghiaccio e superfici scivolose."),
    ("Decanter dell’Acqua Infinita", "Raro", "1.000 mo", "Crea acqua a comando in tre modalità."),
    ("Corda Arrampicante", "Non Comune", "500 mo", "Può muoversi e fissarsi autonomamente."),
    ("Borsa Conservante", "Non Comune", "500 mo", "Contiene più del suo volume reale."),
    ("Mantello della Manta", "Raro", "1.000 mo", "Permette di respirare sott’acqua e nuotare velocemente."),
    ("Cubo di Forza", "Molto Raro", "2.500 mo", "Genera barriere impenetrabili temporanee."),
    ("Mantello dello Sviamento", "Raro", "1.200 mo", "Rende difficili i colpi diretti, vantaggio difensivo."),
    ("Scudo +1", "Non Comune", "500 mo", "Aumenta la Classe Armatura."),
    ("Armatura +1", "Non Comune", "500 mo", "Aumenta la Classe Armatura."),
    ("Cappello del Travestimento", "Non Comune", "500 mo", "Permette travestimenti illusori a volontà."),
    ("Amuleto anti-Localizzazione", "Raro", "1.000 mo", "Protegge contro divinazioni e scrying."),
    ("Pantofole da Ragno", "Non Comune", "500 mo", "Cammini su muri e soffitti."),
    ("Asta Inamovibile", "Non Comune", "500 mo", "Rimane sospesa nell’aria a comando."),
    ("Bracciali della Difesa", "Raro", "1.200 mo", "CA +2 se non si indossa armatura."),
    ("Borsa di Heward", "Non Comune", "500 mo", "Versione compatta e ordinata della borsa conservante."),
    ("Perla del Potere", "Raro", "1.000 mo", "Recupera slot di incantesimo una volta al giorno."),
    ("Bastone della Guarigione", "Raro", "1.200 mo", "Permette di lanciare incantesimi di cura."),
    ("Verga del Patto del Custode", "Raro", "1.200 mo", "Bonus ai TS e concentrazione del Warlock."),
    ("Bastone del Serpente", "Raro", "1.200 mo", "Si trasforma in serpente combattente."),
    ("Globo Fluttuante", "Non Comune", "500 mo", "Luce mobile e sicura."),
]

# ------------------ Tabella Stat Mod ------------------
STAT_MAP = ["Forza", "Destrezza", "Costituzione", "Intelligenza", "Saggezza", "Carisma"]

def extract_relevant_stats(skill_text: str) -> str:
    text = skill_text.replace("(", " (")
    parts = []
    for stat in STAT_MAP:
        if stat in text:
            parts.append(stat)
    seen = set(); ordered = []
    for p in parts:
        if p not in seen:
            ordered.append(p); seen.add(p)
    if not ordered:
        return "Caratteristica rilevante"
    if len(ordered) == 1:
        return ordered[0]
    return f"{ordered[0]} o {ordered[1]}"

def make_statmod_table(doc, ability_label: str, compact=False):
    rows = [
        ["Caratteristica rilevante", "Valore", "Mod CD"],
        [ability_label, "≤ 11", "+2"],
        ["", "12–15", "+1"],
        ["", "16", "±0 (invariata)"],
        ["", "17", "−1"],
        ["", "≥ 18", "−2"],
    ]
    total = doc.width
    w_ability = 0.42 * total
    w_value   = 0.18 * total
    w_modcd   = total - (w_ability + w_value)
    pad = 1.0 if compact else 1.5
    grid = 0.35 if compact else 0.45
    tbl = Table([[Paragraph(str(c), styles["TblHead"]) for c in rows[0]]] +
                [[Paragraph(str(c), styles["TblBody"]) for c in r] for r in rows[1:]],
                colWidths=[w_ability, w_value, w_modcd], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#f6efe0")),
        ("GRID", (0,0), (-1,-1), grid, RULE_LIGHT),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), pad),
        ("RIGHTPADDING", (0,0), (-1,-1), pad),
        ("TOPPADDING", (0,0), (-1,-1), pad),
        ("BOTTOMPADDING", (0,0), (-1,-1), pad),
        ("WORDWRAP", (0,0), (-1,-1), "CJK"),
    ]))
    return tbl

# ------------------ Missioni “compact” selezione ------------------
def is_compact_mission(cls_name: str, title: str) -> bool:
    cls_low = cls_name.lower()
    ttl = title.lower()
    targets = {
        "guerriero": ["caccia alle taglie"],
        "barbaro": ["caccia al mostro", "battuta di caccia"],
        "paladino": ["caccia al male"],
        "ranger": ["caccia ai predatori", "tracciamento dispersi"],
        "warlock": ["indagine su maledizioni"],
    }
    if cls_low in targets:
        return any(k in ttl for k in targets[cls_low])
    return False

# ------------------ Righe livelli/CD/ricompense ------------------
def level_rows(preset=None):
    f_easy = FAILURES["piccola_ferita"]
    f_med  = FAILURES["ferita_grave"]
    f_hard = FAILURES["menomazione"]
    if preset == "social":
        f_med  = FAILURES["reputazione"]
        f_hard = FAILURES["debito"]
    r_easy = f"{REWARDS['Facile']['mo']} + {REWARDS['Facile']['xp']}"
    r_med  = f"{REWARDS['Media']['mo']} + {REWARDS['Media']['xp']}"
    r_hard = f"{REWARDS['Difficile']['mo']}<br/>{REWARDS['Difficile']['xp']}<br/>{REWARDS['Difficile']['bonus']}"
    return [
        ["Difficoltà", "CD", "Ricompense", "Fallimento critico"],
        ["Facile", CD["Facile"], r_easy, f_easy],
        ["Media",  CD["Media"],  r_med,  f_med],
        ["Difficile", CD["Difficile"], r_hard, f_hard],
    ]

# ------------------ Build PDF ------------------
class BookmarkDoc(SimpleDocTemplate):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._outline_idx = 0
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            text = flowable.getPlainText()
            style = flowable.style.name
            if style in ("H1", "CoverTitle"):
                self._outline_idx += 1
                key = f"bk_{self._outline_idx}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=0, closed=False)
            elif style == "H2":
                self._outline_idx += 1
                key = f"bk_{self._outline_idx}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=1, closed=False)

def build_pdf():
    doc = BookmarkDoc(
        PDF_FILENAME, pagesize=A4,
        leftMargin=1.8*cm, rightMargin=1.8*cm,
        topMargin=1.8*cm, bottomMargin=1.8*cm,
        title="Manuale delle attività di downtime.",
    )
    story = []

    # Frontespizio
    story.append(Spacer(1, 5.0*cm))
    story.append(Paragraph("Manuale delle attività di downtime.", styles["TitleCenter"]))
    story.append(Paragraph("Guida per gli avventurieri della mai dimenticata Masadora.", styles["Subtitle"]))
    story.append(Spacer(1, 0.6*cm))
    story.append(Paragraph("A4 • 13 classi • 10 attività per classe • 3 livelli • Modificatori (d12) • Bonus di Classe • Oggetti utili • Appendici B & C", styles["Small"]))
    story.append(PageBreak())

    # Introduzione + Missione speciale (una tantum)
    story.append(Paragraph("Introduzione", styles["H1"]))
    story.append(Paragraph(
        "Manuale di attività di downtime per personaggi di livello 7–10. Ogni attività presenta CD base (14/16/18), "
        "ricompense e possibili conseguenze in caso di fallimento critico. Le sezioni includono ‘Modificatori suggeriti (tira 1d12)’, "
        "‘Bonus/Malus di Classe’, ‘Oggetti utili (dal catalogo)’ e le Appendici B & C per consultazione rapida.",
        styles["Body"]
    ))
    story.append(Spacer(1, 0.1*cm))
    story.append(Paragraph(
        "<b>Uso rapido:</b> scegli la CD base, tira 1d12 sui modificatori di scena, applica bonus di classe e oggetti posseduti; "
        "applica anche il <b>Modificatore di CD in base alle Stat</b> elencato in ogni missione.",
        styles["Small"]
    ))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph("0. Missione di Crescita Personale (DM)", styles["H2"]))
    story.append(Paragraph(
        "Missione speciale di crescita personale. La missione, difficoltà, CD, ricompensa, fallimento critico sono a discrezione del DM. "
        "Il PG può solo indicare lo scopo che vorrebbe raggiungere tramite questa missione.",
        styles["Body"]
    ))
    story.append(PageBreak())

    # Classi: copertina + 10 missioni
    for cls, activities in CLASSES.items():
        add_class_cover(doc, story, cls)
        for idx, (title, desc, skill, dur) in enumerate(activities, start=1):
            compact = is_compact_mission(cls, title)

            mission_block = []
            mission_block.append(Paragraph(cls, styles["H1"]))
            mission_block.append(Paragraph(f"{idx}. {title}", styles["H2_compact"] if compact else styles["H2"]))
            mission_block.append(Paragraph(desc, styles["Body_compact"] if compact else styles["Body"]))
            mission_block.append(Paragraph(
                f"<b>Prova consigliata:</b> {skill} &nbsp;&nbsp; <b>Durata:</b> {dur}",
                styles["Small_compact"] if compact else styles["Small"]
            ))

            # Tabella livelli (presets social per Bardo/Ladro)
            preset = None
            if cls in ("Bardo", "Ladro"):
                low = title.lower()
                if any(k in low for k in ["intrattenimento","diplomazia","spionaggio","truffa","contrabbando","satira","mediazione","jingle"]):
                    preset = "social"
            mission_block.append(make_table(doc, level_rows(preset), compact=compact))

            # Modificatori d12
            category = classify_activity(title, desc, cls)
            mission_block.append(Paragraph("Modificatori suggeriti (tira 1d12)", styles["H3"]))
            mission_block.append(make_mods_table(doc, modifiers_rows(category), compact=compact))

            # Bonus/Malus di Classe
            bonus_rows = class_bonus_rows(cls, category)
            if bonus_rows:
                mission_block.append(Paragraph("Bonus/Malus di Classe (si sommano quando pertinenti)", styles["H3"]))
                mission_block.append(make_class_bonus_table(doc, bonus_rows, compact=compact))

            # Oggetti utili (sempre completi)
            mission_block.append(Paragraph("Oggetti utili (dal catalogo)", styles["H3"]))
            mission_block.append(make_items_table(doc, items_rows(category), compact=compact))

            # Mod Stat
            ability_label = extract_relevant_stats(skill)
            mission_block.append(Paragraph("Modificatore CD in base alle Stat", styles["H3"]))
            mission_block.append(make_statmod_table(doc, ability_label, compact=compact))
            mission_block.append(Paragraph(
                "Se sono elencate due caratteristiche, usa la <b>migliore</b> del personaggio.",
                styles["Tiny"] if compact else styles["Small"]
            ))

            story.append(KeepTogether(mission_block))
            story.append(PageBreak())

    # Appendice – Riepilogo Ricompense & CD
    story.append(Paragraph("Appendice – Riepilogo Ricompense & CD", styles["H1"]))
    app_rows = [
        ["Difficoltà", "CD", "Oro (mo)", "Esperienza (XP)", "Note"],
        ["Facile", CD["Facile"], REWARDS["Facile"]["mo"], REWARDS["Facile"]["xp"], "Compiti a basso rischio"],
        ["Media",  CD["Media"],  REWARDS["Media"]["mo"],  REWARDS["Media"]["xp"],  "Missioni serie"],
        ["Difficile", CD["Difficile"], REWARDS["Difficile"]["mo"], REWARDS["Difficile"]["xp"] + " + " + REWARDS["Difficile"]["bonus"], "Rischio alto"],
    ]
    story.append(make_table(doc, app_rows))
    story.append(PageBreak())

    # Appendice B – Modificatori veloci
    story.append(Paragraph("Appendice B – Modificatori veloci per categoria (tira 1d12)", styles["H1"]))
    for cat_name, table_fn in [
        ("Caccia (tipi di creatura)", roll_rows_caccia),
        ("Negoziazione / Mediazione", roll_rows_negoziazione),
        ("Raccolta / Esplorazione", roll_rows_raccolta),
        ("Scorta / Difesa", roll_rows_scorta),
        ("Infiltrazione / Spionaggio", roll_rows_infiltrazione),
        ("Torneo / Duello", roll_rows_torneo),
        ("Artigianato / Crafting", roll_rows_artigianato),
        ("Rituale / Barriere", roll_rows_rituale),
        ("Professionale / Insegnamento / Eventi", roll_rows_professionale),
        ("Generico", roll_rows_generico),
    ]:
        story.append(Paragraph(cat_name, styles["H2"]))
        story.append(make_mods_table(doc, table_fn()))
        story.append(Spacer(1, 0.1*cm))
    story.append(PageBreak())

    # Appendice C – Catalogo Oggetti
    story.append(Paragraph("Appendice C – Catalogo Oggetti (nome, rarità, costo, descrizione)", styles["H1"]))
    rows = [["Nome", "Rarità", "Costo", "Descrizione"]]
    for name, rarity, cost, desc in ITEMS_CATALOG:
        rows.append([name, rarity, cost, desc])
    story.append(make_catalog_table(doc, rows))

    # Footer finale (solo anno già incluso nel footer dinamico)
    story.append(Spacer(1, 0.3*cm))

    try:
        doc.build(story, onFirstPage=first_page, onLaterPages=later_pages)
        print(f"[OK] Creato: {PDF_FILENAME}")
        if os.name == "nt":
            os.startfile(PDF_FILENAME)
    except Exception as e:
        print("[ERR] build failed:", e)

if __name__ == "__main__":
    build_pdf()
