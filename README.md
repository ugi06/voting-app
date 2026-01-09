# 🎨 Görsel Oylama Uygulaması

Bu uygulama, görsel bir koleksiyonun (illüstrasyon vb.) topluluk tarafından ikili karşılaştırmalar yoluyla oylanmasını sağlayan, bulut tabanlı bir web uygulamasıdır.

## 🚀 Özellikler

- **İkili Karşılaştırma:** Kullanıcılara rastgele iki görsel sunulur ve "A", "B", "İkisi de İyi" veya "İkisi de Kötü" seçenekleriyle oylama yapmaları istenir.
- **Google Sheets Entegrasyonu:** Tüm oylama verileri ve kullanıcı kayıtları bir Google Sheets dosyasında güvenli ve merkezi bir şekilde saklanır.
- **Responsive Tasarım:** Hem bilgisayardan hem de mobil cihazlardan sorunsuz erişim imkanı sağlar.
- **Kullanıcı Kaydı:** Basit bir rumuz (nickname) ile giriş yapılarak kullanıcı bazlı veri takibi yapılır.
- **Veri Güvenliği:** Google Service Account kullanılarak güvenli API bağlantısı kurulur.

## 📁 Proje Yapısı

```text
├── .streamlit/             # Streamlit ayarları ve gizli anahtarlar
├── data/
│   └── database_manager.py # Google Sheets bağlantı motoru
├── images/                 # Oylanacak görsellerin bulunduğu klasör
├── ui/
│   └── streamlit_app.py    # Uygulamanın arayüzü ve ana mantığı
├── requirements.txt        # Gerekli Python kütüphaneleri
└── cleanup_sheets.py       # (Opsiyonel) Veri temizleme ve yedekleme scripti
```

## ⚖️ Lisans ve Telif Hakkı

Bu proje içerisindeki tüm kaynak kodlar ve **`images/` klasöründe yer alan tüm görseller** fikri mülkiyet hakları ile korunmaktadır.

- **Görseller:** Hiçbir şekilde kopyalanamaz, çoğaltılamaz ve NFT platformlarında veya başka mecralarda ticari amaçla kullanılamaz.
- **Kod:** Eğitim ve inceleme amaçlı paylaşılmıştır; yazılı izin alınmadan ticari projelerde kullanılamaz.

© 2026 [Uğur Taşdelen /Vote-App]. Tüm Hakları Saklıdır.