# 🔌 API Kullanım Örnekleri

Bu dokümanda chatbot API'sinin farklı programlama dillerinde nasıl kullanılacağını bulabilirsiniz.

## 📋 İçindekiler
- [Python](#python-örnekleri)
- [JavaScript (Node.js)](#javascript-nodejs)
- [JavaScript (Browser)](#javascript-browser)
- [cURL](#curl-örnekleri)
- [Postman Collection](#postman)

---

## Python Örnekleri

### Temel Kullanım

```python
import requests

# API base URL
BASE_URL = "http://localhost:8000"

# 1. Yeni oturum başlat
session_data = {
    "email": "ahmet@example.com",
    "username": "Ahmet Yılmaz"
}

response = requests.post(f"{BASE_URL}/api/session/start", json=session_data)
session = response.json()
chat_id = session["chat_id"]

print(f"Chat ID: {chat_id}")
print(f"Hoş geldin mesajı: {session['message']}")

# 2. Mesaj gönder
message_data = {
    "chat_id": chat_id,
    "message": "Proje ödemesi nasıl yapılıyor?"
}

response = requests.post(f"{BASE_URL}/api/chat", json=message_data)
result = response.json()

print(f"Cevap: {result['assistant_message']}")
print(f"Veritabanından mı?: {result['was_from_database']}")

# 3. Geçmişi al
response = requests.get(f"{BASE_URL}/api/chat/history/{chat_id}")
history = response.json()

print(f"Toplam mesaj: {history['total_messages']}")
```

### Async/Await ile

```python
import aiohttp
import asyncio

async def chat_example():
    async with aiohttp.ClientSession() as session:
        # Session başlat
        async with session.post(
            "http://localhost:8000/api/session/start",
            json={"email": "test@test.com", "username": "Test"}
        ) as resp:
            data = await resp.json()
            chat_id = data["chat_id"]
        
        # Mesaj gönder
        async with session.post(
            "http://localhost:8000/api/chat",
            json={"chat_id": chat_id, "message": "Merhaba!"}
        ) as resp:
            data = await resp.json()
            print(data["assistant_message"])

asyncio.run(chat_example())
```

### Context-Aware Sohbet

```python
import requests

BASE_URL = "http://localhost:8000"

class ChatBot:
    def __init__(self, email, username):
        # Session oluştur
        response = requests.post(f"{BASE_URL}/api/session/start", json={
            "email": email,
            "username": username
        })
        self.chat_id = response.json()["chat_id"]
    
    def send(self, message):
        """Mesaj gönder"""
        response = requests.post(f"{BASE_URL}/api/chat", json={
            "chat_id": self.chat_id,
            "message": message
        })
        result = response.json()
        return result["assistant_message"]
    
    def history(self):
        """Geçmişi al"""
        response = requests.get(f"{BASE_URL}/api/chat/history/{self.chat_id}")
        return response.json()["messages"]

# Kullanım
bot = ChatBot("user@example.com", "Kullanıcı")

# Context-aware sohbet
print(bot.send("SEO hizmetleriniz neler?"))
print(bot.send("Bunun maliyeti ne kadar?"))  # Önceki soruyu hatırlar
print(bot.send("Teşekkürler!"))

# Geçmişi görüntüle
for msg in bot.history():
    print(f"{msg['role']}: {msg['content']}")
```

---

## JavaScript (Node.js)

### Axios ile

```javascript
const axios = require('axios');

const BASE_URL = 'http://localhost:8000';

async function main() {
    try {
        // 1. Session başlat
        const sessionRes = await axios.post(`${BASE_URL}/api/session/start`, {
            email: 'user@example.com',
            username: 'Kullanıcı'
        });
        
        const chatId = sessionRes.data.chat_id;
        console.log('Chat ID:', chatId);
        
        // 2. Mesaj gönder
        const chatRes = await axios.post(`${BASE_URL}/api/chat`, {
            chat_id: chatId,
            message: 'Merhaba, nasılsınız?'
        });
        
        console.log('Cevap:', chatRes.data.assistant_message);
        console.log('DB\'den mi?:', chatRes.data.was_from_database);
        
        // 3. Geçmiş al
        const historyRes = await axios.get(`${BASE_URL}/api/chat/history/${chatId}`);
        console.log('Toplam mesaj:', historyRes.data.total_messages);
        
    } catch (error) {
        console.error('Hata:', error.message);
    }
}

main();
```

### Fetch API ile

```javascript
const BASE_URL = 'http://localhost:8000';

async function startChat() {
    // Session başlat
    const sessionRes = await fetch(`${BASE_URL}/api/session/start`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            email: 'test@test.com',
            username: 'Test Kullanıcı'
        })
    });
    
    const session = await sessionRes.json();
    return session.chat_id;
}

async function sendMessage(chatId, message) {
    const response = await fetch(`${BASE_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            chat_id: chatId,
            message: message
        })
    });
    
    const data = await response.json();
    return data.assistant_message;
}

// Kullanım
(async () => {
    const chatId = await startChat();
    const answer = await sendMessage(chatId, 'Proje ödemesi nasıl?');
    console.log(answer);
})();
```

---

## JavaScript (Browser)

### Vanilla JavaScript

```html
<!DOCTYPE html>
<html>
<head>
    <title>Chatbot Demo</title>
</head>
<body>
    <div id="chat"></div>
    <input type="text" id="message" placeholder="Mesajınız...">
    <button onclick="sendMessage()">Gönder</button>

    <script>
        const API_URL = 'http://localhost:8000';
        let chatId = null;

        // Sayfa yüklendiğinde session başlat
        window.onload = async () => {
            const response = await fetch(`${API_URL}/api/session/start`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: 'user@demo.com',
                    username: 'Demo User'
                })
            });
            
            const data = await response.json();
            chatId = data.chat_id;
            addMessage('assistant', data.message);
        };

        async function sendMessage() {
            const input = document.getElementById('message');
            const message = input.value.trim();
            
            if (!message) return;
            
            addMessage('user', message);
            input.value = '';
            
            const response = await fetch(`${API_URL}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    chat_id: chatId,
                    message: message
                })
            });
            
            const data = await response.json();
            addMessage('assistant', data.assistant_message);
        }

        function addMessage(role, content) {
            const chat = document.getElementById('chat');
            const div = document.createElement('div');
            div.className = role;
            div.textContent = content;
            chat.appendChild(div);
        }
    </script>
</body>
</html>
```

---

## cURL Örnekleri

### 1. Session Başlat

```bash
curl -X POST http://localhost:8000/api/session/start \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "Test Kullanıcı"
  }'
```

**Response:**
```json
{
  "chat_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "email": "user@example.com",
  "username": "Test Kullanıcı",
  "message": "Merhaba Test Kullanıcı! Size nasıl yardımcı olabilirim?"
}
```

### 2. Mesaj Gönder

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "message": "Proje ödemesi nasıl yapılıyor?"
  }'
```

**Response:**
```json
{
  "chat_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_message": "Proje ödemesi nasıl yapılıyor?",
  "assistant_message": "Ücretimizi yarı iş başında, kalan yarısını proje sonunda alıyoruz.",
  "timestamp": "2024-10-02T14:30:00",
  "was_from_database": true,
  "similarity_score": 0.98
}
```

### 3. Geçmiş Al

```bash
curl -X GET http://localhost:8000/api/chat/history/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### 4. Health Check

```bash
curl http://localhost:8000/health
```

---

## Postman

### Collection Import

Postman için collection dosyası:

```json
{
  "info": {
    "name": "AI Chatbot API",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Start Session",
      "request": {
        "method": "POST",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"email\": \"test@example.com\",\n  \"username\": \"Test User\"\n}"
        },
        "url": {
          "raw": "http://localhost:8000/api/session/start",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["api", "session", "start"]
        }
      }
    },
    {
      "name": "Send Message",
      "request": {
        "method": "POST",
        "header": [{"key": "Content-Type", "value": "application/json"}],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"chat_id\": \"{{chat_id}}\",\n  \"message\": \"Merhaba!\"\n}"
        },
        "url": {
          "raw": "http://localhost:8000/api/chat",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["api", "chat"]
        }
      }
    },
    {
      "name": "Get History",
      "request": {
        "method": "GET",
        "url": {
          "raw": "http://localhost:8000/api/chat/history/{{chat_id}}",
          "protocol": "http",
          "host": ["localhost"],
          "port": "8000",
          "path": ["api", "chat", "history", "{{chat_id}}"]
        }
      }
    }
  ]
}
```

Bu JSON'u Postman'e import edin: `Import > Raw Text`

---

## 💡 İpuçları

1. **Rate Limiting:** Production ortamında rate limiting ekleyin
2. **Error Handling:** Tüm API çağrılarında hata kontrolü yapın
3. **Timeout:** Uzun sürebilecek istekler için timeout ayarlayın
4. **Retry Logic:** Geçici hatalar için yeniden deneme mantığı ekleyin
5. **Session Yönetimi:** chat_id'yi güvenli bir şekilde saklayın

---

## 🔗 Endpoint Özeti

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| `GET` | `/` | Ana sayfa |
| `GET` | `/health` | Sağlık kontrolü |
| `POST` | `/api/session/start` | Yeni oturum başlat |
| `GET` | `/api/session/{chat_id}` | Oturum bilgisi al |
| `POST` | `/api/chat` | Mesaj gönder |
| `GET` | `/api/chat/history/{chat_id}` | Geçmiş al |
| `GET` | `/docs` | API dokümantasyonu |

Detaylı API dokümantasyonu için: http://localhost:8000/docs

