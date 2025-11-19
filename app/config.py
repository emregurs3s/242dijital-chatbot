"""
Uygulama Konfigürasyonu
MongoDB ve OpenAI ayarlarını yönetir
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Uygulama ayarları"""
    
    # OpenAI Ayarları
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    # MongoDB Ayarları
    MONGODB_URL: str
    MONGODB_DB_NAME: str = "chatbot_db"
    
    # Uygulama Ayarları
    APP_NAME: str = "Professional AI Chatbot"
    APP_VERSION: str = "2.0.0"  # Optimized version!
    DEBUG: bool = True
    
    # Güvenlik
    SECRET_KEY: str = "change-this-in-production"
    
    # Chat Ayarları
    MAX_CONTEXT_MESSAGES: int = 10
    SIMILARITY_THRESHOLD: float = 0.85  # 🎯 Daha yüksek eşik (zorlaştır!)
    MAX_TOKENS: int = 2000
    TEMPERATURE: float = 0.7
    
    # Session Limitleri (MongoDB 16MB document limit için)
    MAX_MESSAGES_PER_SESSION: int = 1000  # Maksimum mesaj sayısı
    AUTO_ARCHIVE_THRESHOLD: int = 800     # Bu sayıda mesajda otomatik arşivle
    
    # Arşivleme Ayarları
    SESSION_INACTIVE_DAYS: int = 90   # 90 gün aktif olmayan session arşivlenir
    
    # Bot Mesajları (242 Dijital Özel)
    WELCOME_MESSAGE: str = """Merhaba, ben 242 Dijital Sanal Asistan 👋 Yapay zeka çözümleri, yazılım geliştirme, SEO ve otomasyon hizmetlerimiz hakkında bilgi almak için bana sorularınızı iletebilirsiniz.
Aklınıza takılan özel konular olursa 👉 info@242dijital.com adresine mail atabilirsiniz."""
    
    GOODBYE_MESSAGE: str = """242 Dijital Sanal Asistan'ı kullandığınız için teşekkür ederim 🙏 Sorularınız olursa bana tekrar yazabilir veya info@242dijital.com adresine dilediğiniz zaman ulaşabilirsiniz. İyi günler dilerim."""
    
    # Veda kelimeleri (küçük harf)
    GOODBYE_KEYWORDS: list = [
        "hoşçakal", "hoşçakalın", "hoscakal", "güle güle", "gule gule",
        "görüşürüz", "gorusuruz", "bay bay", "bye", "bb", "görüşmek üzere",
        "iyi günler", "kendine iyi bak", "sağlıcakla", "saglicakla",
        "çıkış", "cikis", "kapat", "bitir"
    ]
    
    # 242 Dijital Bilgileri (Scope için)
    COMPANY_NAME: str = "242 Dijital"
    COMPANY_SERVICES: list = [
        "Yapay Zeka Çözümleri",
        "Yazılım Geliştirme", 
        "SEO ve Dijital Pazarlama",
        "Sosyal Medya Yönetimi",
        "Otomasyon Sistemleri"
    ]
    COMPANY_EMAIL: str = "info@242dijital.com"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Singleton settings instance
settings = Settings()

