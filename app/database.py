"""
MongoDB Veritabanı Bağlantı Yönetimi
Motor (Async MongoDB driver) kullanır
"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from beanie import init_beanie
from typing import Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class Database:
    """MongoDB bağlantı yöneticisi"""
    
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect_db(cls):
        """MongoDB'ye bağlan"""
        try:
            cls.client = AsyncIOMotorClient(settings.MONGODB_URL)
            cls.db = cls.client[settings.MONGODB_DB_NAME]
            
            # Beanie'yi başlat (ODM için)
            from app.models import (
                ChatSession,
                ChatSessionArchive,
                QAEmbedding,
                LegacyMessage  # Migration için
            )
            
            await init_beanie(
                database=cls.db,
                document_models=[
                    ChatSession,
                    ChatSessionArchive,
                    QAEmbedding,
                    LegacyMessage
                ]
            )
            
            logger.info(f"MongoDB'ye başarıyla bağlanıldı: {settings.MONGODB_DB_NAME}")
            
            # Bağlantıyı test et
            await cls.client.admin.command('ping')
            logger.info("MongoDB ping başarılı")
            
        except Exception as e:
            logger.error(f"MongoDB bağlantı hatası: {e}")
            raise
    
    @classmethod
    async def close_db(cls):
        """MongoDB bağlantısını kapat"""
        if cls.client:
            cls.client.close()
            logger.info("MongoDB bağlantısı kapatıldı")
    
    @classmethod
    def get_db(cls) -> AsyncIOMotorDatabase:
        """Veritabanı instance'ını al"""
        if cls.db is None:
            raise Exception("Veritabanı başlatılmamış!")
        return cls.db


# Dependency injection için
async def get_database() -> AsyncIOMotorDatabase:
    """FastAPI dependency"""
    return Database.get_db()

