"""
MongoDB Modelleri - Optimized Embedded Document Pattern
Beanie ODM kullanır
"""

from beanie import Document, Indexed
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from uuid import uuid4


class MessageItem(BaseModel):
    """Mesaj item - Embedded document"""
    role: str  # 'user' veya 'assistant'
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Metadata
    was_from_database: bool = False
    similarity_score: Optional[float] = None


class ChatSession(Document):
    """
    Sohbet oturumu modeli - Messages embedded
    MongoDB Best Practice: 1 sohbet = 1 document
    """
    
    chat_id: Indexed(str, unique=True) = Field(default_factory=lambda: str(uuid4()))
    email: Indexed(EmailStr)
    username: str
    language: str = "tr"  # Kullanıcı dili: tr, en, ar
    
    # Mesajlar - Array içinde (EMBEDDED)
    messages: List[MessageItem] = []
    
    # İstatistikler
    message_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_activity: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    
    # Son mesaj cache (hızlı erişim için)
    last_user_message: Optional[str] = None
    last_assistant_message: Optional[str] = None
    
    # TTL - Otomatik temizlik için
    expire_at: Optional[datetime] = None  # Set when inactive
    
    class Settings:
        name = "chat_sessions"
        indexes = [
            "chat_id",
            "email",
            [("email", 1), ("created_at", -1)],
            [("last_activity", -1)]
        ]
        # TTL index ayrı tanımlanır
        # expire_at fieldı None olmadığında MongoDB otomatik siler
    
    def add_message(
        self, 
        role: str, 
        content: str,
        was_from_database: bool = False,
        similarity_score: Optional[float] = None
    ):
        """Yeni mesaj ekle"""
        message = MessageItem(
            role=role,
            content=content,
            was_from_database=was_from_database,
            similarity_score=similarity_score
        )
        
        self.messages.append(message)
        self.message_count = len(self.messages)
        self.last_activity = datetime.utcnow()
        
        # Cache güncelle
        if role == "user":
            self.last_user_message = content
        else:
            self.last_assistant_message = content
        
        return message
    
    def get_recent_messages(self, limit: int = 10) -> List[MessageItem]:
        """Son N mesajı al"""
        return self.messages[-limit:] if self.messages else []
    
    def get_context_for_gpt(self, limit: int = 10) -> List[dict]:
        """GPT için context hazırla"""
        recent = self.get_recent_messages(limit)
        return [
            {"role": msg.role, "content": msg.content}
            for msg in recent
        ]


class ChatSessionArchive(Document):
    """
    Arşivlenmiş sohbetler - Cold Storage
    Eski veya tamamlanmış sohbetler buraya taşınır
    """
    
    original_chat_id: Indexed(str)
    email: str
    username: str
    messages: List[dict]  # Compressed/simplified
    message_count: int
    
    # Metadata
    archived_at: datetime = Field(default_factory=datetime.utcnow)
    original_created_at: datetime
    original_last_activity: datetime
    
    # Özet (AI-generated)
    summary: Optional[str] = None
    topics: List[str] = []
    
    class Settings:
        name = "chat_archives"
        indexes = [
            "original_chat_id",
            "email",
            [("archived_at", -1)],
            [("original_chat_id", 1), ("archived_at", 1)]
        ]


class QAEmbedding(Document):
    """Soru-Cevap Embedding modeli"""
    
    question: str
    answer: str
    embedding: List[float]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "qa_embeddings"
        indexes = [
            "question"
        ]


# Legacy support - Eğer eski mesajları migrate etmek gerekirse
class LegacyMessage(Document):
    """
    Eski message collection - Sadece migration için
    Yeni sistemde kullanılmayacak
    """
    message_id: str
    chat_id: Indexed(str)
    role: str
    content: str
    timestamp: datetime
    was_from_database: bool = False
    similarity_score: Optional[float] = None
    
    class Settings:
        name = "messages_legacy"

