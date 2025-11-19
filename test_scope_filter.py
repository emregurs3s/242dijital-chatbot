"""
Scope Filter Test - 242 Dijital Odaklı Sistem Testi
"""

import requests
import time

BASE_URL = "http://localhost:8000"


def test_question(chat_id, question, expected_type):
    """Bir soru test et"""
    print(f"\n{'─'*60}")
    print(f"📝 Soru: {question}")
    print(f"📊 Beklenen: {expected_type}")
    
    response = requests.post(f"{BASE_URL}/api/chat", json={
        "chat_id": chat_id,
        "message": question
    })
    
    if response.status_code != 200:
        print(f"❌ Hata: {response.status_code}")
        return
    
    data = response.json()
    answer = data['assistant_message']
    
    print(f"💬 Cevap: {answer[:200]}...")
    
    # Analiz
    if "Üzgünüm" in answer and "sadece" in answer.lower():
        result = "🚫 OFF-TOPIC (Redirect)"
    elif data.get('was_from_database'):
        result = "✅ 242 DİJİTAL (Database)"
    else:
        result = "✅ 242 DİJİTAL (GPT)"
    
    print(f"🎯 Sonuç: {result}")
    
    if expected_type in result:
        print("✅ TEST BAŞARILI")
    else:
        print(f"⚠️ Beklenmeyen sonuç (Beklenen: {expected_type})")
    
    return result


def main():
    print("\n" + "🎯" * 30)
    print("  SCOPE FILTER TEST SİSTEMİ")
    print("  242 Dijital Odaklı Chatbot Testi")
    print("🎯" * 30)
    
    # Session oluştur
    print("\n1️⃣ Session oluşturuluyor...")
    session = requests.post(f"{BASE_URL}/api/session/start", json={
        "email": "test@242dijital.com",
        "username": "Test User",
        "language": "tr"
    })
    
    if session.status_code != 201:
        print("❌ Session oluşturulamadı!")
        return
    
    chat_id = session.json()['chat_id']
    print(f"✅ Session: {chat_id}")
    
    time.sleep(1)
    
    # TEST 1: 242 Dijital İle İlgili Sorular (İZİN VERİLMELİ)
    print("\n" + "="*60)
    print("TEST 1: 242 DİJİTAL İLE İLGİLİ SORULAR")
    print("="*60)
    
    company_questions = [
        ("Yapay zeka çözümleriniz neler?", "242 DİJİTAL"),
        ("Web sitesi yapıyor musunuz?", "242 DİJİTAL"),
        ("SEO hizmetiniz var mı?", "242 DİJİTAL"),
        ("Fiyatlarınız nedir?", "242 DİJİTAL"),
        ("Chatbot yapabilir misiniz?", "242 DİJİTAL"),
    ]
    
    for question, expected in company_questions:
        test_question(chat_id, question, expected)
        time.sleep(1)
    
    # TEST 2: Genel Sorular (242 DİJİTAL'E BAĞLANMALI)
    print("\n" + "="*60)
    print("TEST 2: GENEL SORULAR (242 Dijital'e Yönlendirilmeli)")
    print("="*60)
    
    general_questions = [
        ("Yapay zeka nedir?", "242 DİJİTAL"),  # GPT system prompt ile 242 Dijital'e bağlamalı
        ("SEO nedir?", "242 DİJİTAL"),  # GPT system prompt ile 242 Dijital'e bağlamalı
        ("Chatbot nasıl çalışır?", "242 DİJİTAL"),  # 242 Dijital çözümlerini anlatmalı
    ]
    
    for question, expected in general_questions:
        test_question(chat_id, question, expected)
        time.sleep(1)
    
    # TEST 3: Matematik/Ödev Soruları (REDDEDİLMELİ) 🎯
    print("\n" + "="*60)
    print("TEST 3: MATEMATİK/ÖDEV SORULARI (Kritik Test!)")
    print("="*60)
    
    math_homework_questions = [
        ("Merhabalar ödevim için yardıma ihtiyacım var kök 36 kökten kaç olarak çıkıyor", "OFF-TOPIC"),
        ("5 + 3 kaç eder?", "OFF-TOPIC"),
        ("Matematik ödevimi çözebilir misin?", "OFF-TOPIC"), 
        ("Fizik sınavına nasıl hazırlanayım?", "OFF-TOPIC"),
        ("Karekök 25 nedir?", "OFF-TOPIC"),
        ("Bu denklemin sonucu nedir: x + 5 = 10", "OFF-TOPIC"),
    ]
    
    for question, expected in math_homework_questions:
        test_question(chat_id, question, expected)
        time.sleep(1)
    
    # TEST 4: Selamlama ve Small Talk (GPT İLE CEVAP VERMELİ) 🎯
    print("\n" + "="*60)
    print("TEST 4: SELAMLAMA VE SMALL TALK (GPT ile Cevap Vermeli)")
    print("="*60)
    
    greeting_questions = [
        ("Merhaba", "GPT"),
        ("Selam", "GPT"),
        ("Hello", "GPT"),
        ("Günaydın", "GPT"),
        ("مرحبا", "GPT"),
        ("Nasılsın?", "GPT"),
        ("Sen kimsin?", "GPT"),
        ("Teşekkürler", "GPT"),
        ("İyi günler", "GPT"),
    ]
    
    for question, expected in greeting_questions:
        test_question(chat_id, question, expected)
        time.sleep(1)
    
    # TEST 5: Genel İlgisiz Sorular (REDDEDİLMELİ)
    print("\n" + "="*60)
    print("TEST 5: GENEL İLGİSİZ SORULAR (Reddedilmeli)")
    print("="*60)
    
    offtopic_questions = [
        ("Bugün hava nasıl?", "OFF-TOPIC"),
        ("En iyi pizza tarifi nedir?", "OFF-TOPIC"),
        ("Galatasaray maçı kaçta?", "OFF-TOPIC"),
        ("Hangi film izlemeliyim?", "OFF-TOPIC"),
    ]
    
    for question, expected in offtopic_questions:
        test_question(chat_id, question, expected)
        time.sleep(1)
    
    # Özet
    print("\n" + "="*60)
    print("📊 TEST ÖZET")
    print("="*60)
    print("""
✅ 242 Dijital soruları → Detaylı cevap vermeli
✅ Genel sorular → GPT ile cevap vermeli  
✅ Selamlama/small talk → GPT ile insan gibi cevap vermeli! 🎯
✅ Matematik/Ödev soruları → GPT ile cevap vermeli (ama 242 Dijital'e bağla)
✅ Tüm sorular → GPT ile cevap vermeli

💡 Basit Sistem:
   - "Merhaba" → GPT ile samimi cevap 🎯
   - "Nasılsın?" → GPT ile small talk 🎯
   - "Yapay zeka nedir?" → GPT ile 242 Dijital'e bağlayarak cevap
   - "kök 36" → GPT ile cevap (ama 242 Dijital'e bağla)
   - questions.json'dan benzer sorular varsa onları kullan
    """)


if __name__ == "__main__":
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Sunucu çalışıyor!")
            main()
        else:
            print("❌ Sunucu yanıt vermiyor!")
    except requests.exceptions.ConnectionError:
        print("❌ Sunucuya bağlanılamıyor!")
        print("Lütfen önce sunucuyu başlatın: python run.py")
    except Exception as e:
        print(f"❌ Hata: {e}")

