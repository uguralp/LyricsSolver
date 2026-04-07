import whisper
import warnings
import os
import sys

# Performans ve gereksiz uyarıları gizlemek için
warnings.filterwarnings("ignore")

def extract_lyrics(mp3_file_path, model_size="base"):
    """
    Lokal Whisper modeli ile MP3 dosyasından metin çıkarır.
    model_size: 'tiny', 'base', 'small', 'medium', 'large'
    Büyük modeller daha doğru çeviri/yazıya döküm sağlar ancak daha fazla RAM/İşlemci kullanır.
    """
    if not os.path.exists(mp3_file_path):
        print(f"Hata: Dosya bulunamadı -> {mp3_file_path}")
        return

    print(f"'{model_size}' boyutundaki Whisper modeli yükleniyor...")
    print("(Not: Model ilk çalıştırmada ücretsiz olarak bilgisayarınıza indirilecektir (API key YOK).)")
    
    # Modeli lokal olarak yüklüyoruz. İnternet sadece modeli ilk kez indirirken gerekir.
    model = whisper.load_model(model_size)
    
    print(f"\nModel yüklendi. '{mp3_file_path}' dosyası dinleniyor ve yazeye dökülüyor...")
    # Sesi metne dökme işlemi
    result = model.transcribe(mp3_file_path)
    
    # Çıktıyı txt dosyasına kaydetme
    base_name = os.path.splitext(mp3_file_path)[0]
    output_txt = f"{base_name}_lyrics.txt"
    
    with open(output_txt, "w", encoding="utf-8") as f:
        f.write(result["text"].strip())
        
    print("\n" + "="*50)
    print("ŞARKI SÖZLERİ (LYRICS):")
    print("="*50)
    print(result["text"].strip())
    print("="*50)
    print(f"\nİşlem Tamam! Sözler şu dosyaya kaydedildi: {output_txt}")


if __name__ == "__main__":
    # Test için kullanılacak mp3 dosyasının adını buraya yazın
    sample_mp3 = "sarki.mp3" 
    
    if len(sys.argv) > 1:
        sample_mp3 = sys.argv[1]
    
    # Özellikle Türkçe gibi diller için "small" veya "medium" modeli tavsiye edilir, 
    # başlangıç/test için "base" yeterlidir.
    extract_lyrics(sample_mp3, model_size="base")
