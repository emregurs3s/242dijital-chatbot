"""
MongoDB koleksiyonlarını kontrol et
"""

import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from app.config import settings

load_dotenv()

async def check_collections():
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.MONGODB_DB_NAME]
    
    # Tüm koleksiyonları listele
    collections = await db.list_collection_names()
    
    print("\n" + "=" * 60)
    print("MONGODB KOLEKSIYONLARI")
    print("=" * 60)
    
    for coll_name in collections:
        count = await db[coll_name].count_documents({})
        print(f"\n{coll_name}:")
        print(f"  Dokuman sayisi: {count}")
        
        if count > 0:
            # İlk 1 dokümanı göster
            sample = await db[coll_name].find_one()
            print(f"  Ornekleme: {list(sample.keys())[:5]}...")
        else:
            print(f"  Durum: BOS")
    
    print("\n" + "=" * 60)
    print("\nONERI:")
    print("=" * 60)
    
    # Boş ve gereksiz koleksiyonlar
    unnecessary = []
    
    if "messages_legacy" in collections:
        count = await db["messages_legacy"].count_documents({})
        if count == 0:
            unnecessary.append("messages_legacy")
            print("- messages_legacy: BOS - Migration icin olusturulmus, SILINEBILIR")
    
    if "chat_archives" in collections:
        count = await db["chat_archives"].count_documents({})
        if count == 0:
            unnecessary.append("chat_archives")
            print("- chat_archives: BOS - Arsivleme icin hazir ama henuz kullanilmiyor, SILINEBILIR")
    
    if unnecessary:
        print(f"\n\nToplamda {len(unnecessary)} koleksiyon silinebilir.")
        print("Silmek icin:")
        for coll in unnecessary:
            print(f"  db.{coll}.drop()")
    else:
        print("\nTum koleksiyonlar aktif olarak kullaniliyor.")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(check_collections())

