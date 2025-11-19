"""
Embedding ve Akıllı Arama Servisi
Vektör benzerlik hesaplamaları yapar
"""

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Optional, Tuple
import json
import logging
from app.models import QAEmbedding
from app.services.openai_service import openai_service
from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Embedding ve arama servisi"""
    
    async def initialize_qa_embeddings(self, questions_file: str = "questions.json"):
        """
        Questions.json dosyasındaki soruları embedding'e çevir ve MongoDB'ye kaydet
        
        Args:
            questions_file: Soru-cevap JSON dosyası
        """
        try:
            # Mevcut embedding sayısını kontrol et
            existing_count = await QAEmbedding.count()
            
            if existing_count > 0:
                logger.info(f"Veritabanında {existing_count} embedding zaten mevcut")
                return
            
            # JSON dosyasını oku
            try:
                with open(questions_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if not content or content.strip() == '':
                        logger.error(f"JSON dosyası boş: {questions_file}")
                        return
                    qa_data = json.loads(content)
            except json.JSONDecodeError as e:
                logger.error(f"JSON parse hatası: {e}")
                logger.error(f"Dosya içeriği ilk 100 karakter: {content[:100] if content else 'BOŞ'}")
                raise
            
            logger.info(f"{len(qa_data)} soru-cevap çifti yüklendi")
            
            # Her soru için embedding oluştur ve kaydet
            for idx, qa in enumerate(qa_data, 1):
                question = qa.get("question", "")
                answer = qa.get("answer", "")
                
                if not question or not answer:
                    continue
                
                # Embedding oluştur
                embedding = await openai_service.create_embedding(question)
                
                # MongoDB'ye kaydet
                qa_embedding = QAEmbedding(
                    question=question,
                    answer=answer,
                    embedding=embedding
                )
                await qa_embedding.insert()
                
                if idx % 10 == 0:
                    logger.info(f"{idx}/{len(qa_data)} embedding oluşturuldu")
            
            logger.info(f"Toplam {len(qa_data)} embedding başarıyla kaydedildi")
            
        except FileNotFoundError:
            logger.error(f"Dosya bulunamadı: {questions_file}")
        except Exception as e:
            logger.error(f"Embedding başlatma hatası: {e}")
            raise
    
    async def find_similar_question(
        self,
        query: str,
        threshold: float = None
    ) -> Tuple[Optional[str], Optional[float]]:
        """
        Veritabanında en benzer soruyu bul
        
        Args:
            query: Aranacak soru
            threshold: Benzerlik eşiği
            
        Returns:
            (cevap, benzerlik_skoru) veya (None, None)
        """
        try:
            threshold = threshold or settings.SIMILARITY_THRESHOLD
            
            # Query için embedding oluştur
            query_embedding = await openai_service.create_embedding(query)
            query_vector = np.array(query_embedding).reshape(1, -1)
            
            # Tüm embeddinglari al
            all_embeddings = await QAEmbedding.find_all().to_list()
            
            if not all_embeddings:
                logger.warning("Veritabanında embedding bulunamadı")
                return None, None
            
            # En yüksek benzerliği bul
            max_similarity = 0.0
            best_match = None
            
            for qa_emb in all_embeddings:
                db_vector = np.array(qa_emb.embedding).reshape(1, -1)
                similarity = cosine_similarity(query_vector, db_vector)[0][0]
                
                if similarity > max_similarity:
                    max_similarity = similarity
                    best_match = qa_emb
            
            # Threshold kontrolü
            if max_similarity >= threshold and best_match:
                logger.info(
                    f"Benzer soru bulundu: '{best_match.question}' "
                    f"(benzerlik: {max_similarity:.3f})"
                )
                return best_match.answer, float(max_similarity)
            else:
                logger.info(
                    f"Yeterli benzerlikte soru bulunamadı "
                    f"(en yüksek: {max_similarity:.3f})"
                )
                return None, None
                
        except Exception as e:
            logger.error(f"Benzer soru arama hatası: {e}")
            return None, None
    
    async def search_similar_questions(
        self,
        query: str,
        top_k: int = 3,
        threshold: float = None
    ) -> List[Dict]:
        """
        En benzer top K soruyu bul
        
        Args:
            query: Aranacak soru
            top_k: Kaç sonuç döndürülecek
            threshold: Minimum benzerlik eşiği
            
        Returns:
            Benzer sorular listesi
        """
        try:
            threshold = threshold or settings.SIMILARITY_THRESHOLD * 0.8
            
            # Query için embedding oluştur
            query_embedding = await openai_service.create_embedding(query)
            query_vector = np.array(query_embedding).reshape(1, -1)
            
            # Tüm embeddinglari al
            all_embeddings = await QAEmbedding.find_all().to_list()
            
            if not all_embeddings:
                return []
            
            # Benzerlikleri hesapla
            similarities = []
            for qa_emb in all_embeddings:
                db_vector = np.array(qa_emb.embedding).reshape(1, -1)
                similarity = cosine_similarity(query_vector, db_vector)[0][0]
                
                if similarity >= threshold:
                    similarities.append({
                        "question": qa_emb.question,
                        "answer": qa_emb.answer,
                        "similarity": float(similarity)
                    })
            
            # Benzerliklere göre sırala ve top K'yı al
            similarities.sort(key=lambda x: x["similarity"], reverse=True)
            return similarities[:top_k]
            
        except Exception as e:
            logger.error(f"Benzer sorular arama hatası: {e}")
            return []


# Singleton instance
embedding_service = EmbeddingService()

