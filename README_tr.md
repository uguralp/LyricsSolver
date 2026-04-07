# 🎵 Lyrics Solver Pro

*Diğer Diller: [English](README.md)*

Lyrics Solver Pro, **OpenAI'nin Whisper YZ** modellerini kullanarak ses dosyalarından (`.mp3`, `.wav`, `.m4a` vb.) çevrimdışı (offline) olarak müzik sözü/metin çıkartan, modern Spotify temalı bir masaüstü uygulamasıdır. CustomTkinter ile tasarlanmış karanlık (dark) arayüzü, sürükle-bırak desteği ve anlık log/süreç takibi özellikleri ile oldukça kullanışlıdır.

---

## ✨ Özellikler

*   **Tamamen Çevrimdışı (Offline) Yapay Zeka:** Herhangi bir API anahtarı veya internet bağlantısı gerektirmez (sadece kullanmak istediğiniz YZ modeli ilk seferinde otomatik indirilir).
*   **Spotify Esintili Modern Arayüz:** Göze hitap eden yeşil detaylar ve hafif animasyonlarla desteklenmiş karanlık arayüz (Dark Mode).
*   **Sürükle & Bırak Desteği:** Dönüştürmek istediğiniz ses dosyalarını direkt uygulamanın sol menüsüne sürükleyip bırakabilirsiniz.
*   **Canlı Sözler & Arkaplan Logları:** YZ sesi yazıya dökerken, gerçek zamanlı çıktı akışını (zaman damgalı) uygulamanın içinden takip edin.
*   **YZ Model Seçenekleri:** RAM ve İşlemci gücünüze göre sisteminize en uygun Whisper modelini (`tiny`, `base`, `small`, `medium`, `large`) anında seçebilirsiniz.
*   **Dil Formatı:** AI modelini belli bir dile zorlayın veya "Otomatik Algıla" seçeneğiyle kendi başına bulmasına izin verin.
*   **SRT / TXT Dışa Aktarım:** Çıkartılan sözleri senkronize bir altyazı dosyası (`.srt`) veya düz metin dosyası (`.txt`) olarak kaydedin.
*   **İki Dil Desteği:** Arayüz tamamen İngilizce ve Türkçe olarak iki dilli (bilingual) tasarlanmıştır.

---

## ⚙️ Gereksinimler & Kurulum

Bu uygulamayı bilgisayarınızda yerel olarak çalıştırabilmeniz için **Python** ve **FFmpeg** yüklü olmalıdır.

### 1. FFmpeg Kurulumu (Whisper için ZORUNLUDUR)
OpenAI Whisper kütüphanesinin ses formatlarını çözebilmesi için işletim sisteminizde FFmpeg kurulu olmalıdır.

*   **Windows:** 
    *   Komut Satırı / PowerShell kullanarak: `winget install "FFmpeg"`
    *   Veya scoop ile: `scoop install ffmpeg`
    *   Ya da manuel olarak sitesinden indirip Windows PATH ortam değişkenlerine ekleyebilirsiniz.
*   **macOS:** `brew install ffmpeg`
*   **Linux (Ubuntu/Debian):** `sudo apt update && sudo apt install ffmpeg`

### 2. Python Kurulumu
En az **Python 3.8+** sürümünün yüklü olduğundan emin olun. [python.org](https://www.python.org/downloads/) üzerinden indirebilirsiniz. (Windows kurulumu yaparken en baştaki *"Add Python to PATH"* seçeneğini işaretlemeyi ASLA unutmayın.)

---

## 🚀 Projeyi Çalıştırma

1. **Projeyi İndirin (Clone):**
   ```bash
   git clone https://github.com/yourusername/lyrics_solver.git
   cd lyrics_solver
   ```

2. **Sanal Ortam (Virtual Environment) Oluşturun (Opsiyonel ama Önerilir):**
   ```bash
   python -m venv venv
   # Windows için aktif etme:
   venv\Scripts\activate
   # macOS/Linux için aktif etme:
   source venv/bin/activate
   ```

3. **Gerekli Kütüphaneleri Yükleyin:**
   Kütüphaneleri (`customtkinter`, `openai-whisper`, `mutagen`, `tkinterdnd2`, `torch`) otomatik yüklemek için terminalden şu komutu çalıştırın:
   ```bash
   pip install -r requirements.txt
   ```
   *Not: Eğere NVIDIA bir ekran kartınız (GPU) varsa, işlemlerin ÇOK daha hızlı bitmesi için PyTorch kütüphanesini [kendi orjinal sitesinden](https://pytorch.org/) CUDA destekli versiyonuyla manuel kurmanız önerilir.*

---

## 🎮 Kullanım

Tüm gereksinimleri yükledikten sonra ana uygulamayı başlatabilirsiniz:

```bash
python app.py
```

1. **Dosya Seçimi:** Çıkarmak istediğiniz MP3 ses dosyasını sol panele sürükleyip bırakın veya tıklayarak klasörden seçin.
2. **Müzik Dili:** İsterseniz dili net bir şekilde seçin veya uygulamanın dili tahmin etmesi için "Otomatik Algıla" modunda bırakın.
3. **Model:** Bilgisayarınıza uygun YZ modelini seçin ("base" ve "small" hızlı sonuç verir, "medium" ve üstü çok daha mükemmel çeviri/vurgu çıkarır ama güçlü bir işlemci ister).
4. **Çıkar (Extract):** **▶ ÇIKAR** butonuna basın, bilgisayarınızda sonucun kaydedileceği yeri seçip arkanıza yaslanın!

---

## 🛠️ Kullanılan Teknolojiler
* [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern ve özelleştirilebilir arayüz iskeleti.
* [OpenAI Whisper](https://github.com/openai/whisper) - Offline olarak metin çözme algoritmasını sağlayan efsaneleşmiş YZ altyapısı.
* [TkinterDnD2](https://github.com/pmgagne/tkinterdnd2) - Sürükle&bırak mekanizmasını mümkün kılan yapıştırıcı teknoloji.

## 📝 Lisans
Bu proje MIT Lisansı altında açık kaynak olarak geliştirilmiştir.
