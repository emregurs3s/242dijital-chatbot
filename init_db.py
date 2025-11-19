"""
Veritabanını Başlatma ve Embeddings Yükleme Scripti
MongoDB bağlantısını test eder ve questions.json'ı yükler
"""

import asyncio
import sys
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
import logging
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

from app.config import settings
from app.models import ChatSession, ChatSessionArchive, QAEmbedding
from app.services.embedding_service import embedding_service

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def init_database():
    """Veritabanını başlat"""
    try:
        logger.info("🔄 MongoDB'ye bağlanılıyor...")
        
        # MongoDB client oluştur
        client = AsyncIOMotorClient(settings.MONGODB_URL)
        db = client[settings.MONGODB_DB_NAME]
        
        # Bağlantıyı test et
        await client.admin.command('ping')
        logger.info("✅ MongoDB bağlantısı başarılı!")
        
        # Beanie'yi başlat
        await init_beanie(
            database=db,
            document_models=[ChatSession, ChatSessionArchive, QAEmbedding]
        )
        logger.info("✅ Beanie ODM başlatıldı (Embedded Messages Pattern)")
        
        # Embeddings'leri yükle
        logger.info("🔄 Embeddings yükleniyor...")
        await embedding_service.initialize_qa_embeddings()
        logger.info("✅ Embeddings başarıyla yüklendi")
        
        # İstatistikler
        qa_count = await QAEmbedding.count()
        logger.info(f"📊 Veritabanında {qa_count} soru-cevap çifti mevcut")
        
        logger.info("🎉 Veritabanı başlatma tamamlandı!")
        
        # Bağlantıyı kapat
        client.close()
        
    except Exception as e:
        logger.error(f"❌ Hata: {e}")
        logger.error("\n⚠️  Lütfen şunları kontrol edin:")
        logger.error("  1. MongoDB çalışıyor mu?")
        logger.error("  2. .env dosyası var mı ve doğru mu?")
        logger.error("  3. OPENAI_API_KEY ayarlanmış mı?")
        logger.error("  4. questions.json dosyası var mı?")
        sys.exit(1)


if __name__ == "__main__":
    print("=" * 60)
    print("  Professional AI Chatbot - Veritabanı Başlatma")
    print("=" * 60)
    print()
    
    asyncio.run(init_database())

