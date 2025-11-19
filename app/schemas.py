"""
Pydantic Şemaları
API request/response modelleri
"""

from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime


# Request Schemas
class SessionStartRequest(BaseModel):
    """Yeni oturum başlatma isteği"""
    email: EmailStr
    username: str = Field(..., min_length=2, max_length=50)
    language: str = Field(default="tr", pattern="^(tr|en|ar)$")  # Sadece tr, en, ar


class ChatRequest(BaseModel):
    """Mesaj gönderme isteği"""
    chat_id: str
    message: str = Field(..., min_length=1, max_length=2000)


# Response Schemas
class SessionStartResponse(BaseModel):
    """Oturum başlatma cevabı"""
    chat_id: str
    email: str
    username: str
    language: str
    message: str = "Oturum başarıyla oluşturuldu"


class ChatResponse(BaseModel):
    """Mesaj cevabı"""
    chat_id: str
    user_message: str
    assistant_message: str
    timestamp: datetime
    was_from_database: bool
    similarity_score: Optional[float] = None


class MessageHistory(BaseModel):
    """Mesaj geçmişi"""
    message_id: str
    role: str
    content: str
    timestamp: datetime
    was_from_database: bool = False
    similarity_score: Optional[float] = None


class ChatHistoryResponse(BaseModel):
    """Sohbet geçmişi cevabı"""
    chat_id: str
    messages: List[MessageHistory]
    total_messages: int


class ErrorResponse(BaseModel):
    """Hata cevabı"""
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

