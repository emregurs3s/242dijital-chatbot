# 📘 Detaylı Kurulum Rehberi

## İçindekiler
1. [Gereksinimler](#gereksinimler)
2. [MongoDB Kurulumu](#mongodb-kurulumu)
3. [OpenAI API Key Alma](#openai-api-key-alma)
4. [Proje Kurulumu](#proje-kurulumu)
5. [Sık Karşılaşılan Sorunlar](#sık-karşılaşılan-sorunlar)

---

## Gereksinimler

### Yazılımlar
- **Python 3.10 veya üzeri**
  - İndirme: https://www.python.org/downloads/
  - Kurulum sırasında "Add Python to PATH" seçeneğini işaretleyin

- **MongoDB**
  - **Seçenek 1:** Yerel MongoDB (Önerilen - Geliştirme için)
  - **Seçenek 2:** MongoDB Atlas (Cloud - Ücretsiz)

### API Anahtarları
- **OpenAI API Key**
  - Kayıt: https://platform.openai.com/signup
  - API Keys: https://platform.openai.com/api-keys

---

## MongoDB Kurulumu

### Seçenek 1: Yerel MongoDB (Windows)

1. **MongoDB Community Server İndirin**
   - https://www.mongodb.com/try/download/community
   - Windows için MSI installer seçin

2. **Kurulumu Yapın**
   - "Complete" kurulum seçin
   - "Install MongoDB as a Service" seçeneğini işaretleyin
   - "Install MongoDB Compass" (GUI) seçeneğini işaretleyin

3. **MongoDB'yi Başlatın**
   ```powershell
   # Windows Service olarak otomatik başlar
   # Manuel başlatmak için:
   net start MongoDB
   ```

4. **Bağlantıyı Test Edin**
   - MongoDB Compass'ı açın
   - Connection string: `mongodb://localhost:27017`
   - Connect butonuna tıklayın

### Seçenek 2: MongoDB Atlas (Cloud)

1. **Hesap Oluşturun**
   - https://www.mongodb.com/cloud/atlas/register
   - Ücretsiz M0 cluster seçin

2. **Cluster Oluşturun**
   - Provider: AWS, GCP veya Azure seçin
   - Region: Size en yakın bölge (Europe için Ireland veya Frankfurt)
   - Cluster Tier: M0 Sandbox (FREE)
   - Create Cluster

3. **Database User Oluşturun**
   - Security > Database Access
   - Add New Database User
   - Kullanıcı adı ve şifre oluşturun (kaydedin!)
   - Built-in Role: Atlas admin

4. **Network Access Ayarlayın**
   - Security > Network Access
   - Add IP Address
   - "Allow Access from Anywhere" (0.0.0.0/0) - Geliştirme için
   - Production'da spesifik IP kullanın!

5. **Connection String Alın**
   - Databases > Connect
   - "Connect your application"
   - Driver: Python, Version: 3.12 or later
   - Connection string'i kopyalayın:
   ```
   mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
   ```

---

## OpenAI API Key Alma

1. **OpenAI Hesabı Oluşturun**
   - https://platform.openai.com/signup
   - Email doğrulama yapın

2. **Ödeme Yöntemi Ekleyin**
   - Settings > Billing
   - Kredi kartı ekleyin
   - Başlangıç için $5-10 yeterlidir

3. **API Key Oluşturun**
   - https://platform.openai.com/api-keys
   - "Create new secret key"
   - İsim verin (örn: "Chatbot Project")
   - Key'i kopyalayın ve GÜVENLİ BİR YERE kaydedin
   - ⚠️ Bu key bir daha gösterilmez!

4. **Kullanım Limitleri Ayarlayın** (Önerilen)
   - Settings > Limits
   - Aylık limit belirleyin (örn: $50)

---

## Proje Kurulumu

### 1. Projeyi İndirin

```bash
# Git ile
git clone [your-repo-url]
cd newCht

# VEYA ZIP olarak indirip klasöre çıkarın
```

### 2. Virtual Environment Oluşturun (Önerilen)

```powershell
# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1

# Eğer hata alırsanız:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

```bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. .env Dosyası Oluşturun

```bash
# Windows
copy env_template.txt .env

# Linux/Mac
cp env_template.txt .env
```

### 5. .env Dosyasını Düzenleyin

Bir metin editörü ile `.env` dosyasını açın ve düzenleyin:

**Yerel MongoDB için:**
```env
OPENAI_API_KEY=sk-proj-your-actual-api-key-here
OPENAI_MODEL=gpt-4-turbo-preview
EMBEDDING_MODEL=text-embedding-3-small

MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=chatbot_db

APP_NAME=Professional AI Chatbot
APP_VERSION=1.0.0
DEBUG=True

SECRET_KEY=your-random-secret-key-change-in-production

MAX_CONTEXT_MESSAGES=10
SIMILARITY_THRESHOLD=0.75
MAX_TOKENS=2000
TEMPERATURE=0.7
```

**MongoDB Atlas için:**
```env
OPENAI_API_KEY=sk-proj-your-actual-api-key-here
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=chatbot_db
# Diğer ayarlar aynı...
```

### 6. Veritabanını Başlatın

```bash
python init_db.py
```

**Beklenen çıktı:**
```
============================================================
  Professional AI Chatbot - Veritabanı Başlatma
============================================================

2024-10-02 16:30:00 - INFO - 🔄 MongoDB'ye bağlanılıyor...
2024-10-02 16:30:01 - INFO - ✅ MongoDB bağlantısı başarılı!
2024-10-02 16:30:01 - INFO - ✅ Beanie ODM başlatıldı
2024-10-02 16:30:02 - INFO - 🔄 Embeddings yükleniyor...
2024-10-02 16:30:05 - INFO - 10/99 embedding oluşturuldu
...
2024-10-02 16:30:45 - INFO - Toplam 99 embedding başarıyla kaydedildi
2024-10-02 16:30:45 - INFO - 📊 Veritabanında 99 soru-cevap çifti mevcut
2024-10-02 16:30:45 - INFO - 🎉 Veritabanı başlatma tamamlandı!
```

⏱️ **Süre:** İlk çalıştırmada yaklaşık 1-2 dakika sürer (OpenAI API çağrıları)

💰 **Maliyet:** Yaklaşık $0.01-0.05 (99 soru için embedding oluşturma)

### 7. Sunucuyu Başlatın

```bash
python run.py
```

**Beklenen çıktı:**
```
============================================================
  Professional AI Chatbot v1.0.0
============================================================

🚀 Sunucu başlatılıyor...
📍 http://localhost:8000
📚 API Docs: http://localhost:8000/docs

⌨️  Durdurmak için CTRL+C
============================================================

INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 8. Test Edin

Tarayıcınızda açın:
- **Ana Sayfa:** http://localhost:8000
- **Chat Arayüzü:** http://localhost:8000/static/index.html
- **API Docs:** http://localhost:8000/docs

---

## Sık Karşılaşılan Sorunlar

### ❌ "ModuleNotFoundError: No module named 'dotenv'"

**Çözüm:**
```bash
pip install python-dotenv
# VEYA tüm bağımlılıkları tekrar yükle:
pip install -r requirements.txt
```

### ❌ "MongoDB connection failed"

**Çözümler:**
1. MongoDB servisinin çalıştığından emin olun:
   ```powershell
   # Windows
   net start MongoDB
   ```

2. MongoDB Compass ile bağlantıyı test edin

3. `.env` dosyasındaki `MONGODB_URL` doğru mu kontrol edin

4. Firewall MongoDB'yi engelliyor olabilir

### ❌ "OpenAI API Error: Invalid API Key"

**Çözümler:**
1. `.env` dosyasındaki API key'i kontrol edin
2. Key'de ekstra boşluk/karakter yok mu bakın
3. OpenAI dashboard'da key'in aktif olduğunu kontrol edin
4. Billing bilgilerinin eklendiğini kontrol edin

### ❌ "Port 8000 already in use"

**Çözüm:**
```bash
# Farklı port kullanın:
uvicorn app.main:app --host 0.0.0.0 --port 8080

# VEYA 8000 portunu kullanan programı kapatın
```

### ❌ "questions.json not found"

**Çözüm:**
- `questions.json` dosyasının proje kök dizininde olduğundan emin olun
- Dosya adı ve uzantısı tam olarak doğru olmalı

### ❌ Virtual Environment Aktifleştirme Hatası (Windows)

**Hata:**
```
.\venv\Scripts\Activate.ps1 : File cannot be loaded because running scripts is disabled
```

**Çözüm:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 🎉 Başarılı Kurulum Kontrol Listesi

- [ ] Python 3.10+ kurulu
- [ ] MongoDB çalışıyor
- [ ] OpenAI API Key alındı
- [ ] Virtual environment oluşturuldu
- [ ] Bağımlılıklar yüklendi (`pip install -r requirements.txt`)
- [ ] `.env` dosyası oluşturuldu ve düzenlendi
- [ ] `python init_db.py` başarılı
- [ ] `python run.py` çalışıyor
- [ ] http://localhost:8000 açılıyor
- [ ] Chat arayüzü çalışıyor

---

## 📞 Yardım

Sorun yaşıyorsanız:
1. Hata mesajını tam olarak okuyun
2. Yukarıdaki "Sık Karşılaşılan Sorunlar" bölümüne bakın
3. `.env` dosyasının doğru ayarlandığından emin olun
4. MongoDB ve OpenAI API'nin çalıştığını kontrol edin

---

**Başarılar! 🚀**

