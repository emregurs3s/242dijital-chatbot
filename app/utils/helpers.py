"""
Yardımcı fonksiyonlar
"""

from datetime import datetime
from typing import Any, Dict
import logging

logger = logging.getLogger(__name__)


def format_timestamp(dt: datetime) -> str:
    """Timestamp'i string'e çevir"""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def create_error_response(error: str, detail: str = None) -> Dict[str, Any]:
    """Hata response'u oluştur"""
    return {
        "error": error,
        "detail": detail,
        "timestamp": datetime.utcnow()
    }


def sanitize_input(text: str, max_length: int = 2000) -> str:
    """Kullanıcı input'unu temizle"""
    if not text:
        return ""
    
    # Fazla boşlukları temizle
    cleaned = " ".join(text.split())
    
    # Maksimum uzunluğu kontrol et
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    
    return cleaned.strip()

