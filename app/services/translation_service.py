"""
Çeviri Servisi - GPT Translation
3 dilli destek: Türkçe, İngilizce, Arapça
"""

import logging
from typing import Optional
from app.services.openai_service import openai_service

logger = logging.getLogger(__name__)


class TranslationService:
    """GPT tabanlı çeviri servisi"""
    
    # Desteklenen diller
    SUPPORTED_LANGUAGES = {
        "tr": "Türkçe",
        "en": "English",
        "ar": "العربية"
    }
    
    async def translate_to_turkish(self, text: str, source_lang: str) -> str:
        """
        Herhangi bir dilden Türkçe'ye çevir
        
        Args:
            text: Çevrilecek metin
            source_lang: Kaynak dil kodu (en, ar, tr)
            
        Returns:
            Türkçe çeviri
        """
        if source_lang == "tr":
            return text  # Zaten Türkçe
        
        try:
            lang_name = self.SUPPORTED_LANGUAGES.get(source_lang, "Unknown")
            
            prompt = f"""Translate the following text from {lang_name} to Turkish.
Only return the translation, nothing else.

Text to translate:
{text}

Turkish translation:"""
            
            translation = await openai_service.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,  # Düşük = daha tutarlı çeviri
                max_tokens=500
            )
            
            logger.info(f"Translated from {source_lang} to TR: {text[:30]}...")
            return translation.strip()
            
        except Exception as e:
            logger.error(f"Translation error (to TR): {e}")
            return text  # Hata durumunda orijinal metni döndür
    
    async def translate_from_turkish(self, text: str, target_lang: str) -> str:
        """
        Türkçe'den herhangi bir dile çevir
        
        Args:
            text: Türkçe metin
            target_lang: Hedef dil kodu (en, ar, tr)
            
        Returns:
            Hedef dilde çeviri
        """
        if target_lang == "tr":
            return text  # Zaten Türkçe
        
        try:
            lang_name = self.SUPPORTED_LANGUAGES.get(target_lang, "Unknown")
            
            # Arapça için özel prompt
            if target_lang == "ar":
                prompt = f"""Translate the following Turkish text to Arabic.
Use formal, professional Arabic (Modern Standard Arabic).
Only return the Arabic translation, nothing else.

Turkish text:
{text}

Arabic translation:"""
            else:
                prompt = f"""Translate the following Turkish text to {lang_name}.
Use professional, friendly tone.
Only return the translation, nothing else.

Turkish text:
{text}

{lang_name} translation:"""
            
            translation = await openai_service.chat_completion(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=500
            )
            
            logger.info(f"Translated from TR to {target_lang}: {text[:30]}...")
            return translation.strip()
            
        except Exception as e:
            logger.error(f"Translation error (from TR): {e}")
            return text  # Hata durumunda orijinal metni döndür
    
    async def translate_message(
        self,
        text: str,
        user_lang: str,
        to_turkish: bool = True
    ) -> str:
        """
        Mesajı çevir (bidirectional)
        
        Args:
            text: Çevrilecek metin
            user_lang: Kullanıcının dili
            to_turkish: True = Türkçe'ye çevir, False = Kullanıcı diline çevir
            
        Returns:
            Çevrilmiş metin
        """
        if to_turkish:
            return await self.translate_to_turkish(text, user_lang)
        else:
            return await self.translate_from_turkish(text, user_lang)
    
    def get_language_name(self, lang_code: str) -> str:
        """Dil kodundan dil adını al"""
        return self.SUPPORTED_LANGUAGES.get(lang_code, "Turkish")


# Singleton instance
translation_service = TranslationService()

