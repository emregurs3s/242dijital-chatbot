"""
Chat Servisi - Optimized Embedded Messages
Sohbet mantığını yönetir
"""

from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timedelta
from app.models import ChatSession, MessageItem
from app.services.openai_service import openai_service
from app.services.embedding_service import embedding_service
from app.services.profanity_filter import profanity_filter
from app.services.translation_service import translation_service
# Scope filter kaldırıldı - GPT kendisi karar veriyor
from app.config import settings

logger = logging.getLogger(__name__)


class ChatService:
    """Chat işlemlerini yöneten servis - Embedded message pattern"""
    
    async def create_session(self, email: str, username: str, language: str = "tr") -> ChatSession:
        """
        Yeni chat oturumu oluştur
        
        Args:
            email: Kullanıcı email
            username: Kullanıcı adı
            
        Returns:
            Oluşturulan chat session
        """
        try:
            session = ChatSession(
                email=email,
                username=username,
                language=language,
                messages=[]  # Boş mesaj listesi
            )
            await session.insert()
            logger.info(f"Yeni oturum oluşturuldu: {session.chat_id} - {username} ({language})")
            return session
        except Exception as e:
            logger.error(f"Oturum oluşturma hatası: {e}")
            raise
    
    async def get_session(self, chat_id: str) -> Optional[ChatSession]:
        """
        Chat oturumunu al
        
        Args:
            chat_id: Oturum ID
            
        Returns:
            ChatSession veya None
        """
        try:
            session = await ChatSession.find_one(ChatSession.chat_id == chat_id)
            return session
        except Exception as e:
            logger.error(f"Oturum getirme hatası: {e}")
            return None
    
    async def get_chat_history(
        self,
        chat_id: str,
        limit: int = None
    ) -> List[MessageItem]:
        """
        Sohbet geçmişini al
        
        Args:
            chat_id: Oturum ID
            limit: Maksimum mesaj sayısı (None = tümü)
            
        Returns:
            Mesaj listesi
        """
        try:
            session = await self.get_session(chat_id)
            if not session:
                return []
            
            if limit:
                return session.get_recent_messages(limit)
            return session.messages
            
        except Exception as e:
            logger.error(f"Geçmiş getirme hatası: {e}")
            return []
    
    async def add_message_to_session(
        self,
        chat_id: str,
        role: str,
        content: str,
        was_from_database: bool = False,
        similarity_score: Optional[float] = None
    ) -> MessageItem:
        """
        Oturuma mesaj ekle ve kaydet
        
        Args:
            chat_id: Oturum ID
            role: 'user' veya 'assistant'
            content: Mesaj içeriği
            was_from_database: Cevap DB'den mi?
            similarity_score: Benzerlik skoru
            
        Returns:
            Eklenen mesaj
        """
        try:
            session = await self.get_session(chat_id)
            if not session:
                raise ValueError("Geçersiz chat_id")
            
            # Mesajı ekle (embedded)
            message = session.add_message(
                role=role,
                content=content,
                was_from_database=was_from_database,
                similarity_score=similarity_score
            )
            
            # Session'ı kaydet (tüm messages dahil)
            await session.save()
            
            return message
            
        except Exception as e:
            logger.error(f"Mesaj ekleme hatası: {e}")
            raise
    
    async def process_message(
        self,
        chat_id: str,
        user_message: str
    ) -> Tuple[str, bool, Optional[float]]:
        """
        Kullanıcı mesajını işle ve cevap üret (Multilingual)
        
        AKIŞ:
        1. Kullanıcı mesajı → Türkçe'ye çevir (eğer gerekiyorsa)
        2. Türkçe mesajla veritabanında ara
        3. Cevap bul (DB veya GPT)
        4. Cevabı kullanıcının diline çevir
        
        Args:
            chat_id: Oturum ID
            user_message: Kullanıcı mesajı (herhangi bir dilde)
            
        Returns:
            (cevap, db_den_mi, benzerlik_skoru)
        """
        try:
            # Session'ı al (dil bilgisi için)
            session = await self.get_session(chat_id)
            if not session:
                raise ValueError("Geçersiz chat_id")
            
            user_lang = session.language
            logger.info(f"Processing message in {user_lang}: {user_message[:50]}...")
            
            # 🌍 ADIM 1: Kullanıcı mesajını Türkçe'ye çevir
            if user_lang != "tr":
                turkish_message = await translation_service.translate_to_turkish(
                    user_message, user_lang
                )
                logger.info(f"Translated to TR: {turkish_message[:50]}...")
            else:
                turkish_message = user_message
            
            # 1. Veda tespiti (Türkçe mesajda!)
            message_lower = turkish_message.lower().strip()
            for keyword in settings.GOODBYE_KEYWORDS:
                if keyword in message_lower:
                    logger.info(f"Veda mesajı tespit edildi: {keyword}")
                    # Veda mesajını kullanıcının diline çevir
                    goodbye = await translation_service.translate_from_turkish(
                        settings.GOODBYE_MESSAGE,
                        user_lang
                    )
                    return (goodbye, False, None)
            
            # 2. Küfür kontrolü (Türkçe mesajda!)
            has_profanity, found_words = profanity_filter.contains_profanity(turkish_message)
            if has_profanity:
                logger.warning(f"Küfürlü mesaj tespit edildi: {found_words}")
                profanity_warning = "Lütfen nezaket kurallarına uygun bir dil kullanınız. " \
                                   "Size daha iyi yardımcı olabilmem için saygılı bir iletişim önemlidir."
                # Uyarıyı kullanıcının diline çevir
                translated_warning = await translation_service.translate_from_turkish(
                    profanity_warning, user_lang
                )
                return (translated_warning, False, None)
            
            # Scope kontrolü kaldırıldı - GPT kendisi karar veriyor
            
            # 3. Benzer soru ara (Türkçe mesajla!)
            similar_answer, similarity_score = await embedding_service.find_similar_question(
                turkish_message
            )
            
            if similar_answer:
                # Veritabanından cevap bulundu (Türkçe)
                logger.info(f"DB'den cevap döndü (skor: {similarity_score:.3f})")
                
                # 🌍 Cevabı kullanıcının diline çevir
                if user_lang != "tr":
                    translated_answer = await translation_service.translate_from_turkish(
                        similar_answer, user_lang
                    )
                    logger.info(f"Answer translated to {user_lang}")
                    return translated_answer, True, similarity_score
                else:
                    return similar_answer, True, similarity_score
            
            # 4. GPT ile cevap üret (GPT kendisi karar versin!)
            logger.info("DB'de cevap yok, GPT ile cevap üretiliyor")
            
            # GPT ile cevap üret (GPT kendisi karar versin!)
            
            # GPT için context hazırla (son N mesaj)
            history_for_gpt = session.get_context_for_gpt(
                limit=settings.MAX_CONTEXT_MESSAGES
            )
            
            # İlgili bilgileri context olarak ekle (Türkçe mesajla ara!)
            similar_questions = await embedding_service.search_similar_questions(
                turkish_message,
                top_k=3
            )
            
            context = None
            if similar_questions:
                context_parts = []
                for sq in similar_questions:
                    context_parts.append(
                        f"Soru: {sq['question']}\nCevap: {sq['answer']}"
                    )
                context = "\n\n".join(context_parts)
            
            # GPT'den cevap al (Türkçe, SADECE 242 Dijital hizmetleri için)
            gpt_answer = await openai_service.generate_answer(
                question=turkish_message,  # Türkçe soru gönder
                context=context,
                chat_history=history_for_gpt
            )
            
            # 🌍 Cevabı kullanıcının diline çevir
            if user_lang != "tr":
                translated_answer = await translation_service.translate_from_turkish(
                    gpt_answer, user_lang
                )
                logger.info(f"GPT answer translated to {user_lang}")
                return translated_answer, False, None
            else:
                return gpt_answer, False, None
            
        except Exception as e:
            logger.error(f"Mesaj işleme hatası: {e}")
            return (
                "Üzgünüm, şu anda bir teknik sorun yaşıyorum. "
                "Lütfen daha sonra tekrar deneyin.",
                False,
                None
            )
    
    async def handle_chat(
        self,
        chat_id: str,
        user_message: str
    ) -> Dict:
        """
        Chat işlemini baştan sona yönet
        
        Args:
            chat_id: Oturum ID
            user_message: Kullanıcı mesajı
            
        Returns:
            Yanıt bilgileri
        """
        try:
            # Oturumu kontrol et
            session = await self.get_session(chat_id)
            if not session:
                raise ValueError("Geçersiz chat_id")
            
            # Kullanıcı mesajını ekle
            await self.add_message_to_session(chat_id, "user", user_message)
            
            # Cevap üret
            answer, from_db, similarity = await self.process_message(
                chat_id,
                user_message
            )
            
            # Asistan cevabını ekle
            await self.add_message_to_session(
                chat_id,
                "assistant",
                answer,
                was_from_database=from_db,
                similarity_score=similarity
            )
            
            return {
                "chat_id": chat_id,
                "user_message": user_message,
                "assistant_message": answer,
                "timestamp": datetime.utcnow(),
                "was_from_database": from_db,
                "similarity_score": similarity
            }
            
        except Exception as e:
            logger.error(f"Chat işleme hatası: {e}")
            raise
    
    async def archive_old_session(self, chat_id: str) -> bool:
        """
        Eski oturumu arşivle
        
        Args:
            chat_id: Oturum ID
            
        Returns:
            Başarılı mı?
        """
        try:
            from app.models import ChatSessionArchive
            
            session = await self.get_session(chat_id)
            if not session:
                return False
            
            # Arşiv oluştur
            archive = ChatSessionArchive(
                original_chat_id=session.chat_id,
                email=session.email,
                username=session.username,
                messages=[msg.dict() for msg in session.messages],
                message_count=session.message_count,
                original_created_at=session.created_at,
                original_last_activity=session.last_activity
            )
            
            await archive.insert()
            await session.delete()
            
            logger.info(f"Oturum arşivlendi: {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Arşivleme hatası: {e}")
            return False
    
    async def cleanup_inactive_sessions(self, days: int = 90) -> int:
        """
        Aktif olmayan oturumları temizle
        
        Args:
            days: Kaç gündür aktif olmayan
            
        Returns:
            Temizlenen oturum sayısı
        """
        try:
            threshold = datetime.utcnow() - timedelta(days=days)
            
            # Eski oturumları bul ve arşivle
            old_sessions = await ChatSession.find(
                ChatSession.last_activity < threshold
            ).to_list()
            
            count = 0
            for session in old_sessions:
                if await self.archive_old_session(session.chat_id):
                    count += 1
            
            logger.info(f"{count} oturum arşivlendi")
            return count
            
        except Exception as e:
            logger.error(f"Temizleme hatası: {e}")
            return 0


# Singleton instance
chat_service = ChatService()
