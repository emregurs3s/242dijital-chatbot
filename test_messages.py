"""
Mesajların kaydedilip kaydedilmediğini test et
"""

import asyncio
from app.database import Database
from app.models import ChatSession

async def check_messages():
    await Database.connect_db()
    
    # Tüm session'ları al
    sessions = await ChatSession.find_all().to_list()
    
    print(f"\nToplam session sayisi: {len(sessions)}")
    print("=" * 60)
    
    for session in sessions:
        print(f"\nChat ID: {session.chat_id}")
        print(f"Kullanıcı: {session.username} ({session.email})")
        print(f"Mesaj sayısı: {session.message_count}")
        print(f"Oluşturulma: {session.created_at}")
        print(f"Son aktivite: {session.last_activity}")
        
        if session.messages:
            print(f"\nMesajlar:")
            for i, msg in enumerate(session.messages, 1):
                print(f"  {i}. [{msg.role}]: {msg.content[:50]}...")
        else:
            print("UYARI: Mesaj yok!")
        print("-" * 60)
    
    await Database.close_db()

if __name__ == "__main__":
    asyncio.run(check_messages())

