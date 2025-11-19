"""
Çok Dilli Sistem Test Scripti
"""

import requests
import time

BASE_URL = "http://localhost:8000"

def test_language(lang_code, lang_name, test_question):
    """Bir dilde test yap"""
    print(f"\n{'='*60}")
    print(f"  Test: {lang_name} ({lang_code})")
    print(f"{'='*60}")
    
    # 1. Session başlat
    print(f"\n1. Session başlatılıyor ({lang_code})...")
    session_response = requests.post(f"{BASE_URL}/api/session/start", json={
        "email": f"test_{lang_code}@242dijital.com",
        "username": f"Test User ({lang_name})",
        "language": lang_code
    })
    
    if session_response.status_code != 201:
        print(f"❌ Session başlatılamadı: {session_response.text}")
        return
    
    session_data = session_response.json()
    chat_id = session_data['chat_id']
    
    print(f"✅ Session oluşturuldu: {chat_id}")
    print(f"📩 Hoş geldin mesajı:")
    print(f"   {session_data['message'][:100]}...")
    
    # 2. Mesaj gönder
    print(f"\n2. Test sorusu gönderiliyor...")
    print(f"   Soru: {test_question}")
    
    chat_response = requests.post(f"{BASE_URL}/api/chat", json={
        "chat_id": chat_id,
        "message": test_question
    })
    
    if chat_response.status_code != 200:
        print(f"❌ Mesaj gönderilemedi: {chat_response.text}")
        return
    
    chat_data = chat_response.json()
    
    print(f"✅ Cevap alındı!")
    print(f"📬 Asistan cevabı ({lang_code}):")
    print(f"   {chat_data['assistant_message'][:150]}...")
    print(f"   DB'den mi: {chat_data['was_from_database']}")
    if chat_data['similarity_score']:
        print(f"   Benzerlik: {chat_data['similarity_score']:.2%}")
    
    # 3. İkinci soru (context test)
    print(f"\n3. Context test...")
    time.sleep(1)
    
    context_questions = {
        "tr": "Teşekkürler!",
        "en": "Thank you!",
        "ar": "شكراً لك"
    }
    
    context_response = requests.post(f"{BASE_URL}/api/chat", json={
        "chat_id": chat_id,
        "message": context_questions.get(lang_code, "Thanks!")
    })
    
    if context_response.status_code == 200:
        context_data = context_response.json()
        print(f"✅ Context cevabı:")
        print(f"   {context_data['assistant_message'][:100]}...")
    
    print(f"\n{'='*60}")
    print(f"  {lang_name} Testi Tamamlandı ✅")
    print(f"{'='*60}")


def main():
    print("\n" + "🌍" * 30)
    print("  ÇOK DİLLİ CHATBOT TEST SİSTEMİ")
    print("🌍" * 30)
    
    # Türkçe Test
    test_language(
        lang_code="tr",
        lang_name="Türkçe",
        test_question="Yapay zeka çözümleriniz neler?"
    )
    
    time.sleep(2)
    
    # İngilizce Test
    test_language(
        lang_code="en",
        lang_name="English",
        test_question="What are your AI solutions?"
    )
    
    time.sleep(2)
    
    # Arapça Test
    test_language(
        lang_code="ar",
        lang_name="Arabic",
        test_question="ما هي حلول الذكاء الاصطناعي الخاصة بكم؟"
    )
    
    print("\n" + "="*60)
    print("  🎉 TÜM TESTLER TAMAMLANDI!")
    print("="*60)
    print("\n💡 Not: Çeviri kalitesini kontrol edin!")
    print("   - Hoş geldin mesajları çevrilmiş mi?")
    print("   - Cevaplar doğru dilde mi?")
    print("   - Context hafızası çalışıyor mu?")


if __name__ == "__main__":
    try:
        # Sunucu kontrolü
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

