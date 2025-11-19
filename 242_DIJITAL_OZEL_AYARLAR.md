# 🏢 242 Dijital Özel Ayarlar

## 🎯 Özelleştirilmiş Mesajlar

### 1️⃣ Hoş Geldin Mesajı

**Ne Zaman Gösterilir:** Yeni oturum başlatıldığında (`POST /api/session/start`)

**Mesaj:**
```
Merhaba, ben 242 Dijital Sanal Asistan 👋 Yapay zeka çözümleri, yazılım geliştirme, SEO ve otomasyon hizmetlerimiz hakkında bilgi almak için bana sorularınızı iletebilirsiniz.
Aklınıza takılan özel konular olursa 👉 info@242dijital.com adresine mail atabilirsiniz.
```

**Dosya:** `app/config.py` → `WELCOME_MESSAGE`

---

### 2️⃣ Veda Mesajı

**Ne Zaman Gösterilir:** Kullanıcı şu kelimelerden birini yazdığında:
- hoşçakal, hoşçakalın, güle güle
- görüşürüz, bay bay, bye, bb
- iyi günler, kendine iyi bak
- sağlıcakla, çıkış, kapat, bitir

**Mesaj:**
```
242 Dijital Sanal Asistan'ı kullandığınız için teşekkür ederim 🙏 Sorularınız olursa bana tekrar yazabilir veya info@242dijital.com adresine dilediğiniz zaman ulaşabilirsiniz. İyi günler dilerim.
```

**Dosya:** `app/config.py` → `GOODBYE_MESSAGE`, `GOODBYE_KEYWORDS`

---

## 🔧 Nasıl Değiştirilir?

### Mesajları Güncelleme

**`app/config.py`** dosyasını açın:

```python
# Bot Mesajları (242 Dijital Özel)
WELCOME_MESSAGE: str = """İstediğiniz hoş geldin mesajı"""

GOODBYE_MESSAGE: str = """İstediğiniz veda mesajı"""
```

### Veda Kelimelerini Ekleme/Çıkarma

```python
GOODBYE_KEYWORDS: list = [
    "hoşçakal",
    "bye",
    "görüşürüz",
    # Yeni kelimeler ekleyin...
]
```

---

## 📊 Mesaj Akışı

### Yeni Oturum
```
1. Kullanıcı email + username girer
2. Session oluşturulur
3. ✅ WELCOME_MESSAGE otomatik gönderilir
4. Sohbet başlar
```

### Veda Tespiti
```
1. Kullanıcı mesaj yazar
2. Mesaj küçük harfe çevrilir
3. GOODBYE_KEYWORDS listesinde aranır
4. Eşleşme bulunursa:
   ✅ GOODBYE_MESSAGE gönderilir
   🚫 GPT çağrılmaz (tasarruf!)
   🚫 Embedding araması yapılmaz
5. Eşleşme yoksa normal işlem
```

---

## 🎨 Özelleştirme Örnekleri

### Sezonluk Mesajlar

**Yılbaşı:**
```python
WELCOME_MESSAGE: str = """🎄 Merhaba! Yeni yıla özel 242 Dijital Sanal Asistanı...."""
```

**Ramazan:**
```python
GOODBYE_MESSAGE: str = """Hayırlı akşamlar! 🌙 Sorularınız için info@242dijital.com..."""
```

### Farklı Diller

**İngilizce Veda:**
```python
GOODBYE_KEYWORDS: list = [
    # Türkçe
    "hoşçakal", "görüşürüz",
    # English
    "goodbye", "bye", "see you", "farewell"
]

GOODBYE_MESSAGE: str = """Thank you for using 242 Dijital! 🙏
For questions: info@242dijital.com"""
```

---

## 🔍 Test Etme

### Hoş Geldin Mesajı Testi

**API ile:**
```bash
curl -X POST http://localhost:8000/api/session/start \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@242dijital.com",
    "username": "Test Kullanıcı"
  }'
```

**Beklenen:**
```json
{
  "chat_id": "...",
  "message": "Merhaba, ben 242 Dijital Sanal Asistan 👋..."
}
```

### Veda Mesajı Testi

**API ile:**
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "your-chat-id",
    "message": "görüşürüz"
  }'
```

**Beklenen:**
```json
{
  "assistant_message": "242 Dijital Sanal Asistan'ı kullandığınız için...",
  "was_from_database": false
}
```

---

## 📝 Notlar

- ✅ Mesajlar Unicode emoji destekler (👋 🙏 👉)
- ✅ Çok satırlı mesajlar desteklenir
- ✅ Veda tespiti **case-insensitive** (büyük/küçük harf duyarsız)
- ✅ Veda tespiti **substring match** (kelimenin herhangi bir yerinde)
- ⚠️ Veda mesajı sonrası session kapatılmaz (kullanıcı tekrar yazabilir)
- ⚠️ .env dosyasında değil, doğrudan config.py'de (kod içinde)

---

## 🚀 Production İpuçları

1. **A/B Testing:** Farklı hoş geldin mesajları test edin
2. **Analytics:** Veda mesajı ne sıklıkla tetikleniyor?
3. **Özelleştirme:** Sektöre göre mesajları değiştirin
4. **Dil Desteği:** Tarayıcı dilini tespit edip mesajı seçin

---

**242 Dijital Sanal Asistan v2.0**  
**Özel Mesajlar Aktif!** ✅

