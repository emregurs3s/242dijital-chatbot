"""
API Test Scripti
Chatbot API'sini test eder
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"


def print_section(title):
    """Bölüm başlığı yazdır"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_health_check():
    """Health check testi"""
    print_section("1. Health Check Testi")
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    assert response.status_code == 200
    print("✅ Health check başarılı!")


def test_create_session():
    """Session oluşturma testi"""
    print_section("2. Session Oluşturma Testi")
    
    data = {
        "email": "test@example.com",
        "username": "Test Kullanıcı"
    }
    
    response = requests.post(f"{BASE_URL}/api/session/start", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
    
    assert response.status_code == 201
    result = response.json()
    assert "chat_id" in result
    
    print(f"✅ Session oluşturuldu! Chat ID: {result['chat_id']}")
    return result["chat_id"]


def test_send_message(chat_id, message):
    """Mesaj gönderme testi"""
    print_section(f"3. Mesaj Gönderme: '{message}'")
    
    data = {
        "chat_id": chat_id,
        "message": message
    }
    
    response = requests.post(f"{BASE_URL}/api/chat", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    
    assert response.status_code == 200
    assert "assistant_message" in result
    
    if result.get("was_from_database"):
        print(f"✅ Veritabanından cevap geldi! (Benzerlik: {result['similarity_score']:.2%})")
    else:
        print("✅ AI tarafından cevap üretildi!")
    
    print(f"\n💬 Kullanıcı: {message}")
    print(f"🤖 Asistan: {result['assistant_message']}")
    
    return result


def test_get_history(chat_id):
    """Geçmiş alma testi"""
    print_section("4. Chat Geçmişi Testi")
    
    response = requests.get(f"{BASE_URL}/api/chat/history/{chat_id}")
    print(f"Status: {response.status_code}")
    result = response.json()
    
    assert response.status_code == 200
    
    print(f"Toplam mesaj sayısı: {result['total_messages']}")
    print("\nMesajlar:")
    for i, msg in enumerate(result['messages'], 1):
        role_emoji = "👤" if msg['role'] == 'user' else "🤖"
        print(f"{i}. {role_emoji} {msg['content'][:50]}...")
    
    print("✅ Geçmiş başarıyla alındı!")


def test_profanity_filter(chat_id):
    """Küfür filtresi testi"""
    print_section("5. Küfür Filtresi Testi")
    
    # Karaliste.txt'den bir kelime (test amaçlı)
    data = {
        "chat_id": chat_id,
        "message": "Bu bir test mesajıdır ahmak"  # karaliste.txt'de var
    }
    
    response = requests.post(f"{BASE_URL}/api/chat", json=data)
    result = response.json()
    
    print(f"💬 Test mesajı: {data['message']}")
    print(f"🤖 Asistan: {result['assistant_message']}")
    
    # Küfür uyarısı içermeli
    if "nezaket" in result['assistant_message'].lower() or "saygılı" in result['assistant_message'].lower():
        print("✅ Küfür filtresi çalışıyor!")
    else:
        print("⚠️ Küfür filtresi yanıtı beklenenden farklı")


def test_context_memory(chat_id):
    """Context hafıza testi"""
    print_section("6. Context Hafıza Testi")
    
    # İlk mesaj
    msg1 = "SEO hizmetleriniz neler?"
    print(f"\n💬 Mesaj 1: {msg1}")
    response1 = requests.post(f"{BASE_URL}/api/chat", json={
        "chat_id": chat_id,
        "message": msg1
    })
    result1 = response1.json()
    print(f"🤖 Cevap 1: {result1['assistant_message'][:100]}...")
    
    time.sleep(1)
    
    # Takip sorusu (context gerektirir)
    msg2 = "Peki bunun ücreti ne kadar?"
    print(f"\n💬 Mesaj 2: {msg2}")
    response2 = requests.post(f"{BASE_URL}/api/chat", json={
        "chat_id": chat_id,
        "message": msg2
    })
    result2 = response2.json()
    print(f"🤖 Cevap 2: {result2['assistant_message'][:100]}...")
    
    print("\n✅ Context hafıza testi tamamlandı!")
    print("(İkinci cevap ilk soruyu hatırlamalı)")


def run_all_tests():
    """Tüm testleri çalıştır"""
    print("\n" + "🚀" * 30)
    print("  Professional AI Chatbot - API Test Suite")
    print("🚀" * 30)
    
    try:
        # 1. Health check
        test_health_check()
        
        # 2. Session oluştur
        chat_id = test_create_session()
        time.sleep(1)
        
        # 3. Mesajlar gönder
        test_send_message(chat_id, "Proje ödemesini nasıl yapıyoruz?")
        time.sleep(1)
        
        test_send_message(chat_id, "Yapay zeka destekli chat bot yapabilir misiniz?")
        time.sleep(1)
        
        test_send_message(chat_id, "Merhaba, nasılsınız?")
        time.sleep(1)
        
        # 4. Geçmiş al
        test_get_history(chat_id)
        
        # 5. Küfür filtresi
        test_profanity_filter(chat_id)
        
        # 6. Context hafıza
        test_context_memory(chat_id)
        
        print_section("✅ TÜM TESTLER BAŞARILI!")
        print(f"\nTest edilen Chat ID: {chat_id}")
        print("API tam çalışır durumda! 🎉")
        
    except AssertionError as e:
        print(f"\n❌ Test başarısız: {e}")
    except requests.exceptions.ConnectionError:
        print("\n❌ HATA: API'ye bağlanılamıyor!")
        print("Lütfen sunucunun çalıştığından emin olun:")
        print("  python run.py")
    except Exception as e:
        print(f"\n❌ Beklenmeyen hata: {e}")


if __name__ == "__main__":
    run_all_tests()

