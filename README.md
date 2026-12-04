# 🔍 İzbul

**Görsel güvenilirlik ve dijital iz inceleme aracı**

İzbul, yüklediğiniz bir görseldeki teknik izleri inceler ve bulguları teknik jargona boğmadan, sade Türkçe ile açıklar.

> ⚠️ **İzbul kesin hüküm vermez.** "Bu görsel sahte" veya "bu görsel gerçek" demez. Yalnızca ipuçlarını ve yöntemin sınırlarını gösterir.

🔗 **Canlı demo:** [https://omjigi9f9883q6ogzr2zfh.streamlit.app](https://omjigi9f9883q6ogzr2zfh.streamlit.app)

![İzbul ekran görüntüsü](docs/screenshot.png)

## Özellikler

- **Temel profil:** Çözünürlük, dosya boyutu, renk modu ve format bilgisi (JPG, PNG, WEBP)
- **Üst veri (EXIF) analizi:** Kamera modeli, çekim tarihi, düzenleme yazılımı, konum (GPS) varlığı ve yapay zekâ üretim araçlarına ait izler
- **Sıkıştırma farkı analizi (ELA):** Ayarlanabilir kalite ve parlaklıkla fark haritası
- **Sade Türkçe özet:** Bulgular, sınırlılıklar ve öneriler tek bir sonuç kartında

## Önemli sınırlılıklar

- **EXIF yoksa bu sahtelik kanıtı değildir.** WhatsApp, Instagram gibi platformlar yükleme sırasında üst veriyi siler.
- **ELA bir ipucu yöntemidir.** Keskin kenarlar, yazılar ve dokular düzenlenmemiş görsellerde de parlak çıkar. Birden çok kez sıkıştırılmış veya küçültülmüş görsellerde güvenilirliği düşer.
- **Anahtar kelime tabanlı tespit.** Düzenleme ve yapay zekâ izleri bilinen araç adlarıyla aranır. Listede olmayan araçlar kaçabilir, üst veri silinebilir veya değiştirilebilir.
- Hiçbir sonuç tek başına yeterli değildir. Görselin kaynağını ve bağlamını mutlaka araştırın.

## Gizlilik

Yüklenen görseller yalnızca analiz için bellekte işlenir, uygulama tarafından diske kaydedilmez. GPS koordinatları arayüzde gösterilmez, yalnızca konum bilgisinin varlığı belirtilir.

## Kurulum

Python 3.10 veya üzeri gerekir.

```bash
git clone https://github.com/Betulmaden/izbul.git
cd izbul
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Testler

```bash
python -m pytest -v
```

## Proje yapısı
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2026 Betül Maden

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
