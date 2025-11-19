"""
Scope Filter - 242 Dijital İle İlgili Olmayan Soruları Tespit Et
"""

import logging
from typing import Tuple

logger = logging.getLogger(__name__)


class ScopeFilter:
    """242 Dijital kapsamı dışı soruları filtrele"""
    
    # Tamamen ilgisiz konular (direkt reddet)
    OFF_TOPIC_KEYWORDS = {
        # Günlük hayat
        "hava durumu", "weather", "الطقس",
        "yemek tarifi", "recipe", "وصفة", "tarif",
        "futbol", "football", "soccer", "كرة قدم",
        "maç", "skor", "spor", "sport",
        "film", "movie", "dizi", "series", "sinema",
        "müzik", "music", "موسيقى", "şarkı",
        
        # Sağlık/Tıp
        "doktor", "doctor", "طبيب",
        "hastalık", "disease", "مرض",
        "ilaç", "medicine", "دواء",
        "sağlık", "health", "صحة",
        
        # Eğitim/Ödev (KRITIK!) 🎯
        "ödev", "homework", "واجب منزلي",
        "kök", "karekök", "square root", "matematik",
        "matematik", "math", "رياضيات",
        "fizik", "physics", "فيزياء", 
        "kimya", "chemistry", "كيمياء",
        "tarih", "history", "تاريخ",
        "coğrafya", "geography", "جغرافيا",
        "ders", "lesson", "درس",
        "sınav", "exam", "امتحان",
        "test", "quiz", "اختبار",
        "hesapla", "calculate", "احسب",
        "formül", "formula", "معادلة",
        "çöz", "solve", "حل",
        "hesap", "calculation", "حساب",
        "sonuç", "result", "نتيجة",
        
        # Genel Akademik
        "university", "üniversite", "جامعة",
        "okul", "school", "مدرسة",
        "öğrenci", "student", "طالب",
        "öğretmen", "teacher", "معلم",
        
        # Diğer ilgisiz
        "oyun", "game", "لعبة",
        "kitap", "book", "كتاب",
        "seyahat", "travel", "سفر",
        "alışveriş", "shopping", "تسوق"
    }
    
    # 242 Dijital ile ilgili anahtar kelimeler
    COMPANY_KEYWORDS = {
        # Türkçe
        "242 dijital", "242dijital", "yapay zeka", "ai", "chatbot", "bot", "otomasyon",
        "yazılım", "uygulama", "web", "mobil", "site", "e-ticaret",
        "seo", "dijital pazarlama", "sosyal medya", "google ads",
        "proje", "geliştirme", "tasarım", "entegrasyon", "hosting",
        "ödeme", "fiyat", "ücret", "destek", "hizmet", "çözüm",
        
        # İngilizce
        "software", "development", "website", "application", "app",
        "automation", "artificial intelligence", "machine learning",
        "ecommerce", "digital marketing", "social media",
        "project", "design", "integration", "price", "cost", "service",
        
        # Arapça
        "برمجة", "تطوير", "موقع", "تطبيق", "ذكاء اصطناعي",
        "أتمتة", "تسويق", "تصميم", "خدمة"
    }
    
    def is_off_topic(self, question: str) -> Tuple[bool, str]:
        """
        Soru 242 Dijital ile tamamen alakasız mı?
        
        Args:
            question: Kullanıcı sorusu
            
        Returns:
            (alakasız_mı, reddetme_mesajı)
        """
        question_lower = question.lower().strip()
        
        # 1. Açık matematik/ödev ifadeleri (REGEX pattern)
        import re
        math_patterns = [
            r"kök\s*\d+",  # "kök 36", "kök25" vb.
            r"karekök\s*\d+",
            r"\d+\s*\+\s*\d+",  # "5 + 3"
            r"\d+\s*-\s*\d+",   # "10 - 7"
            r"\d+\s*\*\s*\d+",  # "4 * 6"
            r"\d+\s*/\s*\d+",   # "8 / 2"
            r"\d+\s*=\s*\?",    # "x = ?"
            r"çöz.*denklem",    # "denklem çöz"
            r"hesapla.*sonuç",  # "hesapla sonuç"
            r"ödev.*yardım",    # "ödev yardım"
            r"sınav.*konu",     # "sınav konu"
        ]
        
        for pattern in math_patterns:
            if re.search(pattern, question_lower):
                logger.warning(f"Matematik/Ödev pattern tespit edildi: {pattern}")
                return True, self._get_redirect_message()
        
        # 2. Genel off-topic anahtar kelimeler
        for keyword in self.OFF_TOPIC_KEYWORDS:
            if keyword in question_lower:
                logger.info(f"Off-topic keyword tespit edildi: {keyword}")
                return True, self._get_redirect_message()
        
        # 3. Ödev benzeri cümleler (anlam analizi)
        homework_phrases = [
            "ödevim için", "homework help", "yardıma ihtiyacım var",
            "ödev yap", "sınav hazırlık", "ders çalış",
            "hesap yap", "çözüm bul", "sonucu söyle",
            "cevap ver", "nasıl çözülür", "formül ver"
        ]
        
        for phrase in homework_phrases:
            if phrase in question_lower:
                logger.warning(f"Ödev ifadesi tespit edildi: {phrase}")
                return True, self._get_redirect_message()
        
        return False, ""
    
    def _get_redirect_message(self) -> str:
        """Standart redirect mesajı"""
        return """Üzgünüm, ben 242 Dijital'in sanal asistanıyım ve sadece şirketimizin sunduğu hizmetler hakkında bilgi verebiliyorum.

🏢 242 DİJİTAL HİZMETLERİ:
• Yapay zeka chatbot ve otomasyon çözümleri
• Web sitesi ve mobil uygulama geliştirme  
• E-ticaret sistemleri
• SEO ve dijital pazarlama
• Sosyal medya yönetimi

📧 Genel sorularınız için: info@242dijital.com
💼 Hizmetlerimiz hakkında bilgi almak ister misiniz?"""
    
    def is_company_related(self, question: str) -> bool:
        """
        Soru 242 Dijital ile ilgili mi?
        
        Args:
            question: Kullanıcı sorusu
            
        Returns:
            True ise 242 Dijital ile ilgili
        """
        question_lower = question.lower()
        
        # 242 Dijital anahtar kelimelerinden biri var mı?
        for keyword in self.COMPANY_KEYWORDS:
            if keyword in question_lower:
                return True
        
        # Hiçbiri yoksa belirsiz (GPT'nin system prompt'u yönlendirecek)
        return False
    
    def get_scope_hint(self, question: str) -> str:
        """
        GPT'ye scope hakkında ipucu ver
        
        Args:
            question: Kullanıcı sorusu
            
        Returns:
            Scope ipucu metni
        """
        if self.is_company_related(question):
            return "✅ Bu soru 242 Dijital hizmetleriyle ilgili. Detaylı ve yardımcı ol."
        else:
            return "⚠️ Bu soru 242 Dijital ile doğrudan ilgili değil. Nazikçe 242 Dijital hizmetlerine yönlendir."


# Singleton instance
scope_filter = ScopeFilter()

