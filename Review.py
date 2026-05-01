import streamlit as st
import requests
import json
import pandas as pd
import os
import fitz  # PyMuPDF
from io import BytesIO
from docx import Document
from dotenv import load_dotenv

# 1. INITIALISATION ET SIGNATURE
load_dotenv()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-large-latest")
SIGNATURE = "Herman Kandolo — Chercheur en IA"

# 2. CONFIGURATION DE LA PAGE (Doit être la première commande Streamlit)
st.set_page_config(page_title="DeepScholar AI", page_icon="✦", layout="wide")

# STYLE CSS (Boutons et Signature)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&display=swap');
html, body, [class*="css"] { font-family: 'Google Sans', sans-serif !important; }
div.stButton > button { border-radius: 24px !important; font-weight: 500 !important; }
div.stButton > button[kind="primary"] {
    background-color: #1A73E8 !important; color: white !important;
    width: 350px !important; display: block !important; margin: 20px auto !important;
}
.signature { text-align: center; color: #5F6368; font-style: italic; margin-top: 30px; border-top: 1px solid #DADCE0; padding-top: 10px; }
</style>
""", unsafe_allow_html=True)

# 3. FONCTIONS TECHNIQUES
def generate_word_report(data, lang):
    doc = Document()
    title = "Évaluation approfondie du manuscrit" if lang == "Français" else "In-depth Manuscript Evaluation"
    doc.add_heading(title, 0)
    
    doc.add_heading('Analyse Globale', level=1)
    doc.add_paragraph(data.get('analyse', ''))
    
    for sec in data.get('suggestions', []):
        doc.add_heading(sec['titre'], level=2)
        for pt in sec.get('points', []):
            doc.add_paragraph(pt, style='List Bullet')

    doc.add_paragraph("\n" + "-"*30)
    doc.add_paragraph(SIGNATURE).bold = True
    
    buf = BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf

def run_deep_analysis(text, doc_type, lang):
    headers = {"Authorization": f"Bearer {MISTRAL_API_KEY}", "Content-Type": "application/json"}
    prompt = f"Réviseur senior. Réponds en {lang}. JSON format: {{'analyse': '...', 'suggestions': [{{'titre': '...', 'points': []}}], 'fautes': [{{'page': int, 'erreur': '...', 'correction': '...'}}]}}"
    payload = {
        "model": MISTRAL_MODEL,
        "messages": [{"role": "system", "content": prompt}, {"role": "user", "content": text}],
        "response_format": {"type": "json_object"}
    }
    r = requests.post("https://api.mistral.ai/v1/chat/completions", json=payload, headers=headers)
    return r.json()['choices'][0]['message']['content']

# 4. INTERFACE UTILISATEUR
with st.sidebar:
    st.title("✦ IA DeepScholar")
    lang_choice = st.radio("Langue", ["Français", "English"])
    doc_type = st.selectbox("Type", ["🎓 Mémoire Académique", "📘 Thèse de Doctorat", "🔬 Article Scientifique"])
    uploaded_file = st.file_uploader("Importer PDF", type="pdf")

st.markdown(f"<h1 style='text-align: center;'>{doc_type}</h1>", unsafe_allow_html=True)

if uploaded_file:
    if st.button("✦ Lancer l'évaluation", type="primary"):
        with st.spinner("Analyse en cours..."):
            doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
            text = "".join([f"\n[PAGE {p.number+1}]\n{p.get_text()}" for p in doc])
            res = run_deep_analysis(text, doc_type, lang_choice)
            st.session_state.analysis_result = json.loads(res)

# 5. AFFICHAGE DANS L'ORDRE DEMANDÉ
if "analysis_result" in st.session_state:
    data = st.session_state.analysis_result
    
    # A. La Review
    st.subheader("Analyse approfondie")
    st.info(data.get('analyse'))
    for section in data.get('suggestions', []):
        with st.expander(f"📍 {section['titre']}"):
            for pt in section.get('points', []): st.write(f"* {pt}")

    # B. Le Bouton Word (Entre la review et les fautes)
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.download_button(
            label="📥 Télécharger le Rapport Complet (Word)",
            data=generate_word_report(data, lang_choice),
            file_name=f"Evaluation_Herman_Kandolo.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
    st.markdown("---")

    # C. Les Fautes d'orthographe
    st.subheader("📝 Corrections d'orthographe")
    if data.get("fautes"):
        st.table(pd.DataFrame(data["fautes"]))
    
    st.markdown(f"<div class='signature'>{SIGNATURE}</div>", unsafe_allow_html=True)