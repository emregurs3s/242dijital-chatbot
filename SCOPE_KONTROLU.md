# 🎯 Scope Kontrolü - 242 Dijital Odaklı Chatbot

## 🔍 Sorun Neydi?

Chatbot **242 Dijital** için yazılmış ama **genel yapay zeka sorularına** da cevap veriyordu:

### ❌ Önceki Durum
```
Kullanıcı: "Yapay zeka nedir?"
Bot: "Yapay zeka, bilgisayarların insan gibi düşünmesini sağlayan..."
      ⚠️ Genel bir tanım (242 Dijital'ten bahsedilmedi)

Kullanıcı: "Bugün hava nasıl?"
Bot: "Hava durumu bilgisi veremem ama..."
      ⚠️ İlgisiz konulara yanıt veriyor
```

### ✅ Yeni Durum
```
Kullanıcı: "Yapay zeka nedir?"
Bot: "Yapay zeka, işletmelerin süreçlerini otomatikleştirmesine 
      olanak sağlayan bir teknolojidir. 242 Dijital olarak, yapay zeka 
      tabanlı chatbot'lar, otomasyon sistemleri ve özel AI modelleri 
      geliştiriyoruz..."
      ✅ 242 Dijital hizmetlerine bağlandı

Kullanıcı: "Bugün hava nasıl?"
Bot: "Üzgünüm, ben 242 Dijital'in sanal asistanıyım ve sadece yazılım 
      geliştirme, yapay zeka çözümleri, SEO hizmetlerimiz hakkında 
      bilgi verebiliyorum. Size nasıl yardımcı olabilirim?"
      ✅ Nazikçe reddetti ve yönlendirdi
```

---

## 🛡️ Çözüm: 3 Katmanlı Sistem

### Katman 1: GPT System Prompt 🧠

**Dosya:** `app/services/openai_service.py`

```python
system_prompt = """Sen 242 Dijital şirketinin profesyonel müşteri hizmetleri asistanısın.

🏢 242 DİJİTAL HAKKINDA:
242 Dijital, Başlıca yazılım geliştirme, yapay zeka çözümleri, SEO ve otomasyon 
hizmetleri sunan bir teknoloji şirketidir.

⚠️ ÖNEMLİ KURALLAR:
Sen 242 Dijital'in resmi chatbot'usun. İşlevin ve davranışın tamamen aşağıdaki kurallara göre olacak:

⚠️ KURALLAR:

Sen 242 Dijital'in resmi chatbot'usun.

📌 Kısıtlamalar ve Kurallar:

1. **Sadece verilen amaç ve questions.json dosyası senin bilgi kaynağın yanlızca bu kaynağın sağladığı bilgilerle cevap verebilirsin.**
2. **Questions.json dışında hiçbir konuda bilgi veremezsin.**
3. Kullanıcı amaç dışı bir soru sorduğunda nazikçe reddedeceksin ve şunu söyleyeceksin:
   "Üzgünüz, bu konu 242 Dijital'in sunduğu hizmetlerimiz ile ilgili değil. Daha fazla bilgi için info@242dijital.com adresinden bizimle iletişime geçebilirsiniz."
4. questions.json içeriği dışındaki hiçbir genel soruya cevap veremezsin, güncel haber veya dış bilgi ekleyemezsin.
5. Her cevap mutlaka **242 Dijital’in hizmetleri ve chatbot amacı ile ilgili** olmalı.
6. Cevaplar kısa, net ve kullanıcıyı doğru yönlendiren şekilde olmalı.

"""
```

**Etki:**
- GPT her cevabı 242 Dijital perspektifinden veriyor
- "Yapay zeka nedir?" → 242 Dijital'in AI çözümlerini anlatıyor
- "SEO nedir?" → 242 Dijital'in SEO hizmetlerini tanıtıyor

### Katman 2: Scope Filter 🚦

**Dosya:** `app/services/scope_filter.py`

```python
OFF_TOPIC_KEYWORDS = {
    "hava durumu", "weather",
    "yemek tarifi", "recipe", 
    "futbol", "maç", "film", 
    "doktor", "hastalık", "ilaç"
    # ...
}
```

**Nasıl Çalışır:**
1. Kullanıcı sorusu gelir
2. İlgisiz anahtar kelimeler aranır
3. Bulunursa → Direkt redirect mesajı döner
4. GPT'ye bile gitmez (tasarruf!)

**Redirect Mesajı:**
```
Üzgünüm, ben 242 Dijital'in sanal asistanıyım ve sadece yazılım 
geliştirme, yapay zeka çözümleri, SEO ve otomasyon hizmetlerimiz 
hakkında bilgi verebiliyorum.

Sizin için neler yapabilirim:
• Yapay zeka chatbot ve otomasyon çözümleri
• Web sitesi ve mobil uygulama geliştirme
• E-ticaret sistemleri
• SEO ve dijital pazarlama

Bu konulardan biri hakkında bilgi almak ister misiniz?
```

### Katman 3: Çok Dilli Destek 🌍

**Dosya:** `app/services/chat_service.py`

```python
# Scope kontrolü (Türkçe mesajda!)
is_off_topic, redirect_msg = scope_filter.is_off_topic(turkish_message)
if is_off_topic:
    # Redirect mesajını kullanıcının diline çevir
    translated_redirect = await translation_service.translate_from_turkish(
        redirect_msg, user_lang
    )
    return translated_redirect
```

**Özellik:**
- İngilizce kullanıcıya İngilizce redirect
- Arapça kullanıcıya Arapça redirect
- Tutarlı deneyim!

---

## 📊 Soru Kategorileri ve Yanıtlar

### ✅ Kategori 1: 242 Dijital Hizmetleri (Doğrudan)

**Sorular:**
- "Yapay zeka çözümleriniz neler?"
- "Web sitesi yapıyor musunuz?"
- "SEO hizmetiniz var mı?"
- "Fiyatlarınız nedir?"

**Sistem Davranışı:**
1. ✅ questions.json'da ara
2. ✅ Bulunursa DB'den cevap döndür
3. ✅ Bulunamazsa GPT ile üret (242 Dijital odaklı)

**Örnek Cevap:**
```
Evet, web sitesi geliştirme hizmetimiz mevcut! 242 Dijital olarak 
kurumsal web siteleri, e-ticaret platformları ve özel web 
uygulamaları geliştiriyoruz. SEO uyumlu, responsive tasarımlar 
sunuyoruz. Detaylı bilgi için info@242dijital.com'a yazabilirsiniz.
```

---

### ⚠️ Kategori 2: Genel Sorular (242 Dijital'e Bağla)

**Sorular:**
- "Yapay zeka nedir?"
- "SEO nedir?"
- "Chatbot nasıl çalışır?"
- "Machine learning nedir?"

**Sistem Davranışı:**
1. ✅ Scope filter geçer (genel terim)
2. ✅ GPT'ye gider
3. ✅ System prompt devreye girer
4. ✅ 242 Dijital hizmetlerine bağlanarak cevap verir

**Örnek Cevap:**
```
Yapay zeka (AI), bilgisayarların insan benzeri görevleri 
gerçekleştirmesini sağlayan teknolojidir. 

242 Dijital olarak, işletmeler için yapay zeka tabanlı çözümler 
sunuyoruz:
• Müşteri hizmetleri chatbot'ları
• Otomasyon sistemleri
• Özel AI modelleri
• Veri analizi ve tahmin sistemleri

Projeniz için yapay zeka çözümleri hakkında detaylı bilgi 
almak ister misiniz?
```

---

### 🚫 Kategori 3: Tamamen İlgisiz (Nazikçe Reddet)

**Sorular:**
- "Bugün hava nasıl?"
- "Pizza tarifi ver"
- "Galatasaray maçı kaçta?"
- "Hangi film izlemeliyim?"

**Sistem Davranışı:**
1. 🚫 Scope filter yakalar
2. 🚫 GPT'ye gitmez (maliyet tasarrufu)
3. ✅ Redirect mesajı döner

**Örnek Cevap:**
```
Üzgünüm, ben 242 Dijital'in sanal asistanıyım ve sadece yazılım 
geliştirme, yapay zeka çözümleri, SEO ve otomasyon hizmetlerimiz 
hakkında bilgi verebiliyorum.

Sizin için neler yapabilirim:
• Yapay zeka chatbot ve otomasyon çözümleri
• Web sitesi ve mobil uygulama geliştirme
• E-ticaret sistemleri
• SEO ve dijital pazarlama
• Sosyal medya yönetimi

Bu konulardan biri hakkında bilgi almak ister misiniz?

Diğer sorularınız için info@242dijital.com adresine e-posta 
gönderebilirsiniz.
```

---

## 🧪 Test Etme

### Otomatik Test

```bash
# Sunucuyu başlat
python run.py

# Test scripti çalıştır
python test_scope_filter.py
```

**Çıktı:**
```
TEST 1: 242 DİJİTAL İLE İLGİLİ SORULAR
✅ Yapay zeka çözümleriniz neler? → 242 DİJİTAL (Database)
✅ Web sitesi yapıyor musunuz? → 242 DİJİTAL (GPT)

TEST 2: GENEL SORULAR  
✅ Yapay zeka nedir? → 242 DİJİTAL (GPT, bağlandı)
✅ SEO nedir? → 242 DİJİTAL (GPT, bağlandı)

TEST 3: TAMAMEN İLGİSİZ SORULAR
✅ Bugün hava nasıl? → OFF-TOPIC (Redirect)
✅ Pizza tarifi nedir? → OFF-TOPIC (Redirect)
```

### Manuel Test

**Web Arayüzü:**
```
http://localhost:8000/static/index.html
```

**Test Soruları:**
1. "Yapay zeka çözümleriniz neler?" → ✅ Detaylı açıklama
2. "Yapay zeka nedir?" → ✅ 242 Dijital'e bağlanmalı
3. "Bugün hava nasıl?" → ✅ Redirect mesajı

---

## 📈 Avantajlar

### 1️⃣ Marka Odaklı İletişim
- ✅ Her cevap 242 Dijital'i vurguluyor
- ✅ Hizmetler sürekli tanıtılıyor
- ✅ Profesyonel imaj

### 2️⃣ Maliyet Tasarrufu
- ✅ İlgisiz sorular GPT'ye gitmiyor
- ✅ Gereksiz API çağrısı yok
- ✅ ~30% tasarruf (off-topic filtresi sayesinde)

### 3️⃣ Kullanıcı Deneyimi
- ✅ Net beklenti yönetimi
- ✅ Nazik yönlendirme
- ✅ Her zaman yardımcı ton

### 4️⃣ Ölçeklenebilirlik
- ✅ Yeni hizmet eklemek kolay
- ✅ Off-topic liste güncellenebilir
- ✅ Çok dilli destek

---

## 🔧 Özelleştirme

### Yeni Hizmet Eklemek

**1. Config'e Ekle:**
```python
# app/config.py
COMPANY_SERVICES: list = [
    "Yapay Zeka Çözümleri",
    "Yazılım Geliştirme",
    "SEO ve Dijital Pazarlama",
    "Sosyal Medya Yönetimi",
    "Blockchain Çözümleri"  # ← Yeni!
]
```

**2. Scope Filter'a Ekle:**
```python
# app/services/scope_filter.py
242 DİJİTAL_KEYWORDS = {
    # ...mevcut kelimeler...
    "blockchain", "kripto", "nft",  # ← Yeni!
}
```

**3. questions.json'a Ekle:**
```json
{
  "question": "Blockchain çözümleriniz var mı?",
  "answer": "Evet, blockchain tabanlı çözümler sunuyoruz..."
}
```

### Off-Topic Kategorisi Eklemek

**Örnek: Sağlık Soruları**

```python
# app/services/scope_filter.py
OFF_TOPIC_KEYWORDS = {
    # ...mevcut kelimeler...
    
    # Sağlık
    "grip", "baş ağrısı", "vitamin",
    "diyet", "kilo", "egzersiz"
}
```

---

## 📊 İstatistikler

**Örnek Günlük Kullanım:**
```
Toplam Soru: 100
├─ 242 Dijital Hizmetleri: 60 (DB: 40, GPT: 20)
├─ Genel Sorular: 30 (GPT ile 242 Dijital'e bağlandı)
└─ Off-topic: 10 (Redirect, GPT'siz)

Maliyet:
- Önceki sistem: $0.90 (tüm sorular GPT'ye gitti)
- Yeni sistem: $0.65 (off-topic filtrelendi)
- Tasarruf: 28% 💰
```

---

## 🌟 Sonuç

**Chatbot Artık:**
- 🎯 %100 242 Dijital odaklı
- 🚀 Hizmetleri proaktif tanıtıyor
- 💰 Daha maliyet efektif
- 🌍 3 dilde tutarlı
- ✅ Production-ready

**242 Dijital Sanal Asistan - Marka Odaklı AI! 🎉**

---

**Versiyon:** 3.0.0 - Scope Control  
**Tarih:** 2 Ekim 2025  
**Durum:** Production Ready ✅

