"""Streamlit building blocks. No analysis logic lives here."""

import streamlit as st
from PIL import Image

from src.ela_analyzer import ELAResult
from src.models import Report

# EXIF orientation value -> the transpose that makes the photo upright.
_TRANSPOSE = {
    2: Image.Transpose.FLIP_LEFT_RIGHT,
    3: Image.Transpose.ROTATE_180,
    4: Image.Transpose.FLIP_TOP_BOTTOM,
    5: Image.Transpose.TRANSPOSE,
    6: Image.Transpose.ROTATE_270,
    7: Image.Transpose.TRANSVERSE,
    8: Image.Transpose.ROTATE_90,
}

# Blue (not green) for "clear": green would read as "approved".
_LEVEL_ICONS = {"clear": "🔍", "notice": "⚠️", "warning": "🚩"}


def get_orientation(image: Image.Image) -> int:
    """EXIF orientation of the image (1 = already upright)."""
    return image.getexif().get(0x0112, 1)


def for_display(image: Image.Image, orientation: int, max_side: int = 1600) -> Image.Image:
    """Return an upright, screen-sized copy. The original is never changed."""
    method = _TRANSPOSE.get(orientation)
    shown = image.transpose(method) if method else image.copy()
    if shown.mode not in ("RGB", "RGBA", "L"):
        shown = shown.convert("RGB")
    shown.thumbnail((max_side, max_side))
    return shown


def render_report(report: Report) -> None:
    """Draw the plain-language result card."""
    icon = _LEVEL_ICONS.get(report.verdict_level, "🔍")
    box = st.info if report.verdict_level == "clear" else st.warning
    box(f"**{report.headline}**", icon=icon)

    st.subheader("Neler bulundu?")
    st.markdown("\n".join(f"- {item}" for item in report.observations))

    with st.expander("Bu sonucun sınırları (lütfen okuyun)", expanded=True):
        st.markdown("\n".join(f"- {item}" for item in report.limitations))

    with st.expander("Ne yapabilirsiniz?"):
        st.markdown("\n".join(f"- {item}" for item in report.tips))


def render_ela_section(original_view: Image.Image, heatmap_view: Image.Image, result: ELAResult) -> None:
    """Show the original next to its compression-difference map."""
    st.subheader("Sıkıştırma farkı haritası (ELA)")
    left, right = st.columns(2)
    with left:
        st.caption("Yüklenen görsel")
        st.image(original_view, width="stretch")
    with right:
        st.caption(f"Fark haritası (kalite: %{result.quality}, parlaklık çarpanı: {result.scale:.1f})")
        st.image(heatmap_view, width="stretch")

    st.markdown(
        "**Haritayı nasıl okumalı?** Parlak bölgeler, görsel yeniden sıkıştırıldığında "
        "daha çok değişen yerlerdir. Yazılar, keskin kenarlar ve dokulu yüzeyler "
        "düzenlenmemiş görsellerde de parlak çıkar. Dikkat edilecek şey, çevresiyle "
        "uyumsuz görünen ve doğal bir kenar ya da dokuya denk gelmeyen geniş yamalardır. "
        "Yan paneldeki parlaklık ayarı yalnızca haritanın görünümünü değiştirir, "
        "ölçülen sonuçları değiştirmez."
    )


def render_welcome(expanded: bool) -> None:
    """Explain what the app does. Open before an upload, collapsed after."""
    with st.expander("Nasıl çalışır?", expanded=expanded):
        columns = st.columns(3)
        steps = (
            ("1️⃣ Yükleyin", "JPG, PNG veya WEBP biçiminde bir görsel seçin."),
            ("2️⃣ İnceleyin", "İzbul görselin teknik izlerine bakar: üst veri ve sıkıştırma farkları."),
            ("3️⃣ Sonucu okuyun", "Bulgular sade Türkçe ile, sınırlılıklarıyla birlikte açıklanır."),
        )
        for column, (title, text) in zip(columns, steps):
            with column.container(border=True):
                st.markdown(f"**{title}**")
                st.write(text)

        st.markdown(
            "**İzbul neye bakar?** Boyut ve renk bilgisi, kamera ve yazılım kayıtları, "
            "konum bilgisinin varlığı, yapay zekâ araçlarına ait izler ve görselin "
            "yeniden sıkıştırıldığında nasıl değiştiği."
        )
        st.markdown(
            "**İzbul ne yapmaz?** \"Sahte\" ya da \"gerçek\" demez. Yalnızca ipuçlarını "
            "gösterir, karar size aittir."
        )


def render_footer() -> None:
    """Closing note shown on every page state."""
    st.divider()
    st.caption(
        "İzbul ipucu verir, kanıt sunmaz. Önemli bir karar vermeden önce görselin "
        "kaynağını ve bağlamını mutlaka başka yollarla da doğrulayın."
    )


def render_summary(report: Report) -> None:
    """Summary tab: headline, limits and tips (no observation list)."""
    icon = _LEVEL_ICONS.get(report.verdict_level, "🔍")
    box = st.info if report.verdict_level == "clear" else st.warning
    box(f"**{report.headline}**", icon=icon)

    st.subheader("Bu sonucun sınırları")
    st.markdown("\n".join(f"- {item}" for item in report.limitations))

    st.subheader("Ne yapabilirsiniz?")
    st.markdown("\n".join(f"- {item}" for item in report.tips))


def render_observations(report: Report) -> None:
    """Details tab: everything that was found about the file."""
    st.subheader("Neler bulundu?")
    st.markdown("\n".join(f"- {item}" for item in report.observations))


def render_summary(report: Report) -> None:
    """Summary tab: headline, then limits and tips in bordered cards."""
    icon = _LEVEL_ICONS.get(report.verdict_level, "🔍")
    box = st.info if report.verdict_level == "clear" else st.warning
    box(f"**{report.headline}**", icon=icon)

    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("#### ⚖️ Bu sonucun sınırları")
        st.markdown("\n".join(f"- {item}" for item in report.limitations))
    with right.container(border=True):
        st.markdown("#### 🧭 Ne yapabilirsiniz?")
        st.markdown("\n".join(f"- {item}" for item in report.tips))


def render_observations(report: Report) -> None:
    """Details tab: everything that was found, in a bordered card."""
    with st.container(border=True):
        st.markdown("#### 🗂️ Neler bulundu?")
        st.markdown("\n".join(f"- {item}" for item in report.observations))


def render_ela_guide() -> None:
    """Short reading guide shown above the ELA map."""
    left, right = st.columns(2)
    with left.container(border=True):
        st.markdown("**🔎 Dikkat edilecekler**")
        st.markdown(
            "- Çevresinden belirgin farklı, geniş ve düzgün yamalar\n"
            "- Doğal bir kenar ya da dokuya denk gelmeyen parlak alanlar"
        )
    with right.container(border=True):
        st.markdown("**✋ Tek başına anlam taşımaz**")
        st.markdown(
            "- Yazılar, keskin kenarlar ve dokulu yüzeyler parlak çıkar\n"
            "- Küçültülmüş veya defalarca paylaşılmış görsellerde harita karmaşık görünür"
        )
