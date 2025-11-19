# 📊 Proje Özeti - Professional AI Chatbot

## 🎯 Proje Hakkında

Bu proje, **OpenAI GPT-4** ve **MongoDB** kullanarak geliştirilmiş, akıllı arama ve sohbet geçmişi özelliklerine sahip **profesyonel bir chatbot sistemi**dir.

---

## ✨ Temel Özellikler

### 1. 🧠 Akıllı Arama (Semantic Search)
- **OpenAI Embeddings** kullanarak sorular vektörlere dönüştürülür
- **Cosine Similarity** ile veritabanında en benzer soru aranır
- Benzerlik skoru **%75'in üzerindeyse** hazır cevap döner
- Benzerlik düşükse **GPT-4 ile yeni cevap üretilir**

**Nasıl Çalışır:**
```
Kullanıcı Sorusu → Embedding → Vektör Karşılaştırma
                                    ↓
                    Yüksek Benzerlik? → EVET → Hazır Cevap
                                    ↓
                                   HAYIR → GPT-4 → Yeni Cevap
```

### 2. 💬 Context-Aware Sohbet
- Son **10 mesaj** hafızada tutulur
- Kullanıcının önceki sorularını hatırlar
- Doğal, akıcı konuşma deneyimi sağlar

**Örnek:**
```
Kullanıcı: "SEO hizmetleriniz neler?"
Bot: "SEO hizmetimiz analiz, optimizasyon ve raporlama içerir."

Kullanıcı: "Bunun maliyeti ne kadar?"  ← Önceki soruyu hatırlar!
Bot: "SEO hizmetimizin fiyatı projenin kapsamına göre belirlenir..."
```

### 3. 🔒 Küfür Filtresi
- `karaliste.txt` dosyasından 698 küfür kelimesi yüklenir
- Gerçek zamanlı içerik kontrolü
- Küfürlü mesajlara nazik uyarı verir

### 4. 👤 Oturum Yönetimi
- Her kullanıcı için benzersiz **chat_id** oluşturulur
- Email ve kullanıcı adı ile oturum başlatılır
- Tüm sohbet geçmişi kaydedilir
- LocalStorage ile oturum kalıcılığı

### 5. 📊 Veritabanı Yapısı (MongoDB)

**Collections:**

**chat_sessions** - Kullanıcı oturumları
```json
{
  "chat_id": "uuid",
  "email": "user@example.com",
  "username": "Ahmet",
  "created_at": "2024-10-02T14:00:00",
  "last_activity": "2024-10-02T15:30:00",
  "is_active": true
}
```

**messages** - Tüm mesajlar
```json
{
  "message_id": "uuid",
  "chat_id": "uuid",
  "role": "user/assistant",
  "content": "Mesaj içeriği",
  "timestamp": "2024-10-02T14:05:00",
  "was_from_database": false,
  "similarity_score": null
}
```

**qa_embeddings** - Soru-Cevap Vektörleri
```json
{
  "question": "Proje ödemesi nasıl yapılıyor?",
  "answer": "Ücretimizi yarı iş başında, kalan yarısını proje sonunda alıyoruz.",
  "embedding": [0.123, -0.456, 0.789, ...],  // 1536 boyutlu vektör
  "created_at": "2024-10-02T12:00:00"
}
```

---

## 🏗️ Mimari

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Browser)                       │
│                  HTML + CSS + JavaScript                    │
│            (Modern, Responsive, Real-time UI)               │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST API
┌──────────────────────▼──────────────────────────────────────┐
│                  BACKEND (FastAPI)                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  API Endpoints                                      │   │
│  │  • POST /api/session/start                          │   │
│  │  • POST /api/chat                                   │   │
│  │  • GET  /api/chat/history/{chat_id}                 │   │
│  └─────────────────────────────────────────────────────┘   │
│                         │                                   │
│  ┌──────────────────────▼────────────────────────────┐     │
│  │  Services Layer                                   │     │
│  │  • ChatService      - Ana sohbet mantığı          │     │
│  │  • OpenAIService    - GPT & Embeddings            │     │
│  │  • EmbeddingService - Vektör arama                │     │
│  │  • ProfanityFilter  - Küfür kontrolü              │     │
│  └──────────────────────┬────────────────────────────┘     │
└─────────────────────────┼──────────────────────────────────┘
                          │
┌─────────────────────────▼──────────────────────────────────┐
│                    DATA LAYER                              │
│  ┌─────────────────────────┐  ┌──────────────────────┐    │
│  │   MongoDB (Beanie ODM)  │  │  OpenAI API          │    │
│  │   • chat_sessions       │  │  • GPT-4             │    │
│  │   • messages            │  │  • Embeddings        │    │
│  │   • qa_embeddings       │  │                      │    │
│  └─────────────────────────┘  └──────────────────────┘    │
└────────────────────────────────────────────────────────────┘
```

---

## 📁 Proje Yapısı

```
newCht/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI ana uygulama
│   ├── config.py            # Ayarlar
│   ├── database.py          # MongoDB bağlantısı
│   ├── models.py            # Beanie modelleri
│   ├── schemas.py           # Pydantic şemaları
│   ├── services/
│   │   ├── __init__.py
│   │   ├── chat_service.py      # Sohbet mantığı
│   │   ├── openai_service.py    # OpenAI entegrasyonu
│   │   ├── embedding_service.py # Vektör arama
│   │   └── profanity_filter.py  # Küfür filtresi
│   └── utils/
│       ├── __init__.py
│       └── helpers.py           # Yardımcı fonksiyonlar
│
├── frontend/
│   ├── index.html          # Ana HTML
│   ├── styles.css          # Modern CSS
│   └── app.js              # Frontend logic
│
├── questions.json          # Soru-Cevap veritabanı (99 adet)
├── karaliste.txt          # Küfür listesi (698 kelime)
│
├── init_db.py             # Veritabanı başlatma
├── run.py                 # Sunucu başlatma
├── test_api.py            # API test scripti
│
├── requirements.txt       # Python bağımlılıkları
├── env_template.txt       # .env şablonu
├── .gitignore
│
├── README.md              # Ana dokümantasyon
├── KURULUM_REHBERI.md     # Detaylı kurulum
├── API_ORNEKLER.md        # API kullanım örnekleri
└── PROJE_OZETI.md         # Bu dosya
```

---

## 🔄 İstek Akışı

### Örnek: Kullanıcı Mesaj Gönderdiğinde

```
1. Frontend (app.js)
   └─> POST /api/chat
       {
         "chat_id": "abc123",
         "message": "Proje ödemesi nasıl?"
       }

2. FastAPI (main.py)
   └─> chat_service.handle_chat()

3. Chat Service (chat_service.py)
   ├─> Kullanıcı mesajını kaydet (MongoDB)
   ├─> profanity_filter.contains_profanity() → Küfür var mı?
   │   └─> Varsa: Uyarı mesajı dön
   │   └─> Yoksa: Devam et
   │
   ├─> embedding_service.find_similar_question()
   │   ├─> OpenAI: Mesajı embedding'e çevir
   │   ├─> MongoDB: Tüm qa_embeddings'leri al
   │   ├─> NumPy: Cosine similarity hesapla
   │   └─> Benzerlik > %75?
   │       ├─> EVET: Hazır cevabı dön
   │       └─> HAYIR: GPT'ye git
   │
   └─> openai_service.generate_answer()
       ├─> Son 10 mesajı context olarak al
       ├─> Benzer soruları referans olarak ekle
       ├─> GPT-4'e gönder
       └─> Yeni cevap üret

4. Cevabı kaydet (MongoDB)
5. Frontend'e dön
6. Frontend: Mesajı ekranda göster
```

---

## 📈 Performans & Maliyet

### OpenAI API Maliyetleri (Tahmini)

**İlk Kurulum:**
- 99 soru için embedding: ~$0.01 - $0.05
- **Tek seferlik**

**Kullanım Başına:**
- Embedding (arama): ~$0.0001 / mesaj
- GPT-4 (yeni cevap): ~$0.01 - $0.05 / mesaj

**Optimizasyon:**
- Benzer sorular DB'den dönüyor → GPT kullanımı %70 azalıyor
- Ortalama 100 mesajda sadece 30'u GPT kullanıyor

### Hız
- DB cevabı: ~200-500ms
- GPT cevabı: ~2-5 saniye
- Embedding arama: ~100-200ms

---

## 🔐 Güvenlik

✅ **Uygulanan:**
- Küfür filtresi
- Input sanitization
- CORS middleware
- Environment variables (.env)

⚠️ **Production için Eklenm ali:**
- Rate limiting
- API key rotation
- Database encryption
- HTTPS/SSL
- User authentication
- JWT tokens
- Input validation (daha katı)

---

## 🚀 Kurulum Özeti

```bash
# 1. Bağımlılıkları yükle
pip install -r requirements.txt

# 2. .env oluştur
copy env_template.txt .env
# MongoDB ve OpenAI bilgilerini gir

# 3. Veritabanını başlat
python init_db.py

# 4. Sunucuyu çalıştır
python run.py

# 5. Tarayıcıda aç
http://localhost:8000/static/index.html
```

---

## 🧪 Test

```bash
# API testlerini çalıştır
python test_api.py

# Manuel test için
# 1. http://localhost:8000/docs - Swagger UI
# 2. Postman Collection (API_ORNEKLER.md'de)
```

---

## 📚 Dokümantasyon Dosyaları

1. **README.md** - Genel bakış ve hızlı başlangıç
2. **KURULUM_REHBERI.md** - Adım adım detaylı kurulum
3. **API_ORNEKLER.md** - Tüm dillerde API kullanım örnekleri
4. **PROJE_OZETI.md** - Bu dosya (teknik detaylar)

---

## 🎯 Öne Çıkan Özellikler

### 1. Hibrit Yaklaşım
- **%75+ benzerlik:** Hazır cevap (hızlı, ucuz)
- **%75- benzerlik:** AI üretimi (akıllı, esnek)

### 2. Context Hafıza
- Son 10 mesaj hafızada
- Doğal, akıcı konuşma
- "Bunu" "O" gibi referansları anlar

### 3. Gerçek Zamanlı
- WebSocket yerine REST API (basit, güvenilir)
- Typing indicator
- Smooth animasyonlar

### 4. Modern UI/UX
- Responsive tasarım
- Gradient backgrounds
- Smooth transitions
- Mobile-first approach

---

## 🔮 Gelecek Geliştirmeler

### Öncelik 1 (Temel)
- [ ] WebSocket desteği (gerçek zamanlı)
- [ ] Rate limiting
- [ ] User authentication (JWT)
- [ ] Admin panel

### Öncelik 2 (Gelişmiş)
- [ ] Çoklu dil desteği
- [ ] Ses mesajları
- [ ] Dosya yükleme
- [ ] Analytics dashboard

### Öncelik 3 (İleri Seviye)
- [ ] Multi-tenant desteği
- [ ] Custom training
- [ ] A/B testing
- [ ] Auto-scaling

---

## 📊 Teknoloji Stack

| Kategori | Teknoloji | Versiyon | Açıklama |
|----------|-----------|----------|----------|
| **Backend** | FastAPI | 0.104.1 | Async web framework |
| **Database** | MongoDB | - | NoSQL veritabanı |
| **ODM** | Beanie | 1.23.6 | Async MongoDB ODM |
| **AI** | OpenAI | 1.3.7 | GPT-4 & Embeddings |
| **Vector** | NumPy | 1.26.2 | Vektör işlemleri |
| **ML** | Scikit-learn | 1.3.2 | Cosine similarity |
| **Frontend** | Vanilla JS | - | Bağımlılık yok |

---

## 👨‍💻 Geliştirici Notları

### Kod Kalitesi
- Type hints kullanımı
- Docstrings (Google style)
- Async/await pattern
- Error handling
- Logging

### Best Practices
- Singleton pattern (servisler)
- Dependency injection
- Configuration management
- Separation of concerns

### Performans
- Async MongoDB driver (Motor)
- Connection pooling
- Efficient embedding search
- Minimal frontend dependencies

---

## 📞 Destek

Sorularınız için:
- API Docs: http://localhost:8000/docs
- Test Script: `python test_api.py`
- Loglara bakın: Console output

---

## 📝 Lisans

Bu proje özel kullanım içindir.

---

**Versiyon:** 1.0.0  
**Son Güncelleme:** 2 Ekim 2025  
**Geliştirici:** Professional AI Chatbot Team  

🎉 **Başarılı bir proje!**

