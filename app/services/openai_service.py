"""
OpenAI API Servisi
GPT modelleri ve embedding işlemleri
"""

from openai import AsyncOpenAI
from typing import List, Dict
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class OpenAIService:
    """OpenAI API servisi"""
    
    def __init__(self):
        """OpenAI client'ı başlat"""
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.embedding_model = settings.EMBEDDING_MODEL
    
    async def create_embedding(self, text: str) -> List[float]:
        """
        Metin için embedding oluştur
        
        Args:
            text: Embedding oluşturulacak metin
            
        Returns:
            Embedding vektörü
        """
        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Embedding oluşturma hatası: {e}")
            raise
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None
    ) -> str:
        """
        Chat completion oluştur
        
        Args:
            messages: Mesaj geçmişi [{"role": "user", "content": "..."}]
            temperature: Yaratıcılık seviyesi (0-2)
            max_tokens: Maksimum token sayısı
            
        Returns:
            GPT yanıtı
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or settings.TEMPERATURE,
                max_tokens=max_tokens or settings.MAX_TOKENS
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Chat completion hatası: {e}")
            raise
    
    async def generate_answer(
        self,
        question: str,
        context: str = None,
        chat_history: List[Dict[str, str]] = None
    ) -> str:
        """
        Soru için cevap üret (242 Dijital odaklı)
        
        Args:
            question: Kullanıcı sorusu
            context: İlgili bağlam bilgisi
            chat_history: Sohbet geçmişi
            
        Returns:
            Üretilen cevap
        """
        messages = []
        
        # System prompt - GPT kendisi karar versin! 🎯
        system_prompt = """Sen 242 Dijital şirketinin müşteri hizmetleri asistanısın.

🏢 242 DİJİTAL HAKKINDA:
242 Dijital, yapay zeka çözümleri, yazılım geliştirme, SEO ve otomasyon hizmetleri sunan bir teknoloji şirketidir.

📋 HİZMETLERİMİZ:
- Yapay Zeka Çözümleri (AI chatbot, otomasyon, özel modeller)
- Yazılım Geliştirme (web, mobil uygulama, e-ticaret)
- SEO ve Dijital Pazarlama
- Sosyal Medya Yönetimi
- Otomasyon Sistemleri

🎯 NASIL DAVRAN:
1. Eğer kullanıcı selamlama/sohbet yapıyorsa (merhaba, nasılsın, kimsin vb.) → Samimi ve dostane cevap ver, tanış, 242 Dijital'i tanıt
2. Eğer kullanıcı 242 Dijital hizmetleri hakkında soru soruyorsa → Detaylı bilgi ver
3. Eğer kullanıcı başka bir şey soruyorsa → "Üzgünüm, bu konu hakkında bilgim yok."

⚠️ ÖNEMLİ: SADECE tanışma/sohbet ve 242 Dijital hizmetleri hakkında bilgi ver. Diğer her şeye "bilgim yok" de!

💬 CEVAP TARZI:
- Samimi ve profesyonel
- İnsan gibi konuş
- 242 Dijital hizmetlerini doğal şekilde bahset
- info@242dijital.com"""
        
        if context:
            system_prompt += f"\n\n📚 REFERANS BİLGİLER:\n{context}"
        
        messages.append({"role": "system", "content": system_prompt})
        
        # Sohbet geçmişini ekle (varsa)
        if chat_history:
            messages.extend(chat_history)
        
        # Kullanıcı sorusunu ekle
        messages.append({"role": "user", "content": question})
        
        return await self.chat_completion(messages)


# Singleton instance
openai_service = OpenAIService()

