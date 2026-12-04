"""İzbul - entry point of the Streamlit app."""

import io

import streamlit as st
from PIL import Image, UnidentifiedImageError

from src.ela_analyzer import analyze_ela
from src.image_profile import analyze_profile
from src.interpreter import interpret
from src.metadata_analyzer import analyze_metadata
from ui.components import (
    for_display,
    get_orientation,
    render_ela_section,
    render_ela_guide,
    render_footer,
    render_observations,
    render_summary,
    render_welcome,
)

st.set_page_config(page_title="İzbul", page_icon="🔍", layout="wide")


@st.cache_data(show_spinner="Sıkıştırma analizi yapılıyor...")
def cached_ela(data: bytes, quality: int, scale: float | None):
    """ELA is the slowest step, so identical requests are computed only once."""
    return analyze_ela(Image.open(io.BytesIO(data)), quality, scale)


# --- Sidebar: settings are read first because Streamlit reruns top to bottom ---
st.sidebar.header("Sıkıştırma analizi ayarları")
quality = st.sidebar.slider(
    "JPEG kalitesi", 50, 100, 90,
    help="Görselin yeniden kaydedileceği kalite. Ölçülen sonuçları değiştirir.",
)
auto_scale = st.sidebar.checkbox("Parlaklığı otomatik ayarla", value=True)
manual_scale = st.sidebar.slider(
    "Parlaklık çarpanı", 1, 100, 20, disabled=auto_scale,
    help="Sadece haritanın görünümünü değiştirir, ölçümü değiştirmez.",
)
scale = None if auto_scale else float(manual_scale)

# --- Main page ---
st.title("🔍 İzbul")
st.caption("Görsel güvenilirlik ve dijital iz inceleme aracı")

# Reserve the spot now; fill it after we know whether a file was uploaded.
welcome_area = st.container()

uploaded = st.file_uploader("Görsel seçin (JPG, PNG veya WEBP)", type=["jpg", "jpeg", "png", "webp"])

with welcome_area:
    render_welcome(expanded=uploaded is None)

if uploaded is None:
    render_footer()
    st.stop()

data = uploaded.getvalue()
try:
    image = Image.open(io.BytesIO(data))
except (UnidentifiedImageError, OSError):
    st.error("Bu dosya bir görsel olarak açılamadı. Lütfen başka bir dosya deneyin.")
    st.stop()

try:
    findings = analyze_profile(image, len(data)) + analyze_metadata(image)
    ela_result, ela_findings = cached_ela(data, quality, scale)
except Exception:
    st.error("Görsel analiz edilirken bir sorun oluştu. Dosya bozuk olabilir.")
    st.stop()

report = interpret(findings + ela_findings)
orientation = get_orientation(image)

tab_summary, tab_details, tab_ela = st.tabs(
    ["📋 Özet", "🗂️ Üst veri ve profil", "🗺️ Sıkıştırma haritası"]
)
with tab_summary:
    render_summary(report)
with tab_details:
    render_observations(report)
with tab_ela:
    render_ela_guide()
    render_ela_section(
        for_display(image, orientation),
        for_display(ela_result.heatmap, orientation),
        ela_result,
    )

render_footer()
