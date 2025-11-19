"""
Küfür Filtresi Servisi
karaliste.txt dosyasını kullanarak içerik moderasyonu yapar
"""

import re
from typing import Set, Tuple
import logging

logger = logging.getLogger(__name__)


class ProfanityFilter:
    """Küfür filtresi sınıfı"""
    
    def __init__(self, blacklist_file: str = "karaliste.txt"):
        """
        Args:
            blacklist_file: Küfür listesi dosya yolu
        """
        self.blacklist: Set[str] = set()
        self.load_blacklist(blacklist_file)
    
    def load_blacklist(self, file_path: str):
        """Karaliste dosyasını yükle"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.blacklist = {
                    line.strip().lower() 
                    for line in f 
                    if line.strip()
                }
            logger.info(f"{len(self.blacklist)} küfür kelimesi yüklendi")
        except FileNotFoundError:
            logger.warning(f"Karaliste dosyası bulunamadı: {file_path}")
            self.blacklist = set()
        except Exception as e:
            logger.error(f"Karaliste yükleme hatası: {e}")
            self.blacklist = set()
    
    def contains_profanity(self, text: str) -> Tuple[bool, list]:
        """
        Metinde küfür olup olmadığını kontrol et
        
        Args:
            text: Kontrol edilecek metin
            
        Returns:
            (küfür_var_mı, bulunan_kelimeler)
        """
        if not text:
            return False, []
        
        # Metni küçük harfe çevir ve kelimelere ayır
        text_lower = text.lower()
        
        # Alfanumerik olmayan karakterleri temizle
        cleaned_text = re.sub(r'[^a-züğışçö\s]', '', text_lower)
        words = cleaned_text.split()
        
        found_profanity = []
        
        # Kelimeleri kontrol et
        for word in words:
            if word in self.blacklist:
                found_profanity.append(word)
        
        # Metin içinde geçen küfürleri de kontrol et (substring match)
        for profanity in self.blacklist:
            if len(profanity) > 3 and profanity in text_lower:
                if profanity not in found_profanity:
                    found_profanity.append(profanity)
        
        return len(found_profanity) > 0, found_profanity
    
    def clean_text(self, text: str, replacement: str = "***") -> str:
        """
        Metindeki küfürleri temizle
        
        Args:
            text: Temizlenecek metin
            replacement: Küfürlerin yerine konacak karakter
            
        Returns:
            Temizlenmiş metin
        """
        cleaned = text
        
        for profanity in self.blacklist:
            # Case-insensitive replacement
            pattern = re.compile(re.escape(profanity), re.IGNORECASE)
            cleaned = pattern.sub(replacement, cleaned)
        
        return cleaned


# Singleton instance
profanity_filter = ProfanityFilter()

