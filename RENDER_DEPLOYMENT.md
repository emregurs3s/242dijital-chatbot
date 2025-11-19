# 🚀 Render Deployment Rehberi

## Render'a Deploy Etme Adımları

### 1. Render Dashboard'a Git
https://dashboard.render.com/

### 2. New Web Service Oluştur
- "New +" butonuna tıkla
- "Web Service" seç
- GitHub repo'nuzu bağla

### 3. Ayarları Yapılandır

**Build & Deploy:**
- **Name:** `242dijital-chatbot`
- **Region:** Frankfurt (veya en yakın)
- **Branch:** `main`
- **Root Directory:** `242chatbot` (önemli!)
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `python start.py`

**Environment Variables:**
Aşağıdaki environment variable'ları ekle:

```
MONGODB_URI=mongodb+srv://your-connection-string
OPENAI_API_KEY=sk-your-openai-api-key
ENVIRONMENT=production
DEBUG=false
PYTHON_VERSION=3.11.0
```

### 4. Deploy Et
- "Create Web Service" butonuna tıkla
- Deploy işlemi başlayacak (5-10 dakika sürebilir)

### 5. Health Check
Deploy tamamlandıktan sonra:
```
https://your-app-name.onrender.com/health
```
Bu endpoint'e gidince `{"status": "healthy"}` dönmeli.

### 6. WebSocket Test
Browser console'da:
```javascript
const socket = io('https://your-app-name.onrender.com');
socket.on('connect', () => console.log('Connected!'));
```

## 🔧 Sorun Giderme

### WebSocket Bağlantı Hatası
Eğer WebSocket bağlanamıyorsa:

1. **Start Command'i kontrol et:**
   - `python start.py` olmalı (socketio_app kullanıyor)
   - `uvicorn app.main:app` YANLIŞ (Socket.io çalışmaz)

2. **Logs'u kontrol et:**
   - Render Dashboard > Logs
   - "Socket.io initialized" mesajını ara

3. **CORS ayarlarını kontrol et:**
   - `app/main.py` içinde `allow_origins=["*"]` olmalı

### Free Plan Limitasyonları
- 15 dakika inaktivite sonrası uyur
- İlk istek 30-60 saniye sürebilir (cold start)
- Aylık 750 saat ücretsiz

## 📝 Notlar

- **Root Directory:** Render'da `242chatbot` klasörünü root olarak ayarla
- **Python Version:** 3.11 önerilir
- **MongoDB:** Atlas kullan (ücretsiz tier yeterli)
- **OpenAI:** API key'i environment variable olarak ekle

## 🔗 Faydalı Linkler

- [Render Docs](https://render.com/docs)
- [FastAPI + Socket.io](https://python-socketio.readthedocs.io/)
- [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
