"""
FastAPI Ana Uygulama - Optimized Embedded Messages
Professional AI Chatbot API v2.0
"""

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
import os
import socketio

from app.config import settings
from app.database import Database
from app.schemas import (
    SessionStartRequest,
    SessionStartResponse,
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse,
    MessageHistory,
    ErrorResponse
)
from app.services.chat_service import chat_service
from app.services.embedding_service import embedding_service

# Logging yapılandırması
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Uygulama başlangıç ve kapanış işlemleri"""
    # Başlangıç
    logger.info("🚀 Uygulama başlatılıyor...")
    
    try:
        # MongoDB bağlantısı
        await Database.connect_db()
        logger.info("✅ MongoDB bağlantısı kuruldu")
        
        # Embeddings'leri başlat
        await embedding_service.initialize_qa_embeddings()
        logger.info("✅ Embeddings hazır")
        
        logger.info(f"🎉 {settings.APP_NAME} v{settings.APP_VERSION} hazır!")
        logger.info("📊 Optimized embedded message pattern aktif!")
        
    except Exception as e:
        logger.error(f"❌ Başlatma hatası: {e}")
        raise
    
    yield
    
    # Kapanış
    logger.info("👋 Uygulama kapatılıyor...")
    await Database.close_db()


# FastAPI uygulaması
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="OpenAI + MongoDB ile geliştirilmiş profesyonel chatbot (Optimized)",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://242dijital.com",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint - Frontend'i serve et
@app.get("/", tags=["Frontend"])
async def root():
    """Ana sayfa - Frontend index.html"""
    index_path = os.path.join("frontend", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    else:
        return {
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "online",
            "architecture": "embedded_messages",
            "message": "Chatbot API çalışıyor! 🤖"
        }


@app.get("/health", tags=["Health"])
async def health_check():
    """Sağlık kontrolü"""
    return {
        "status": "healthy",
        "database": "connected",
        "architecture": "optimized_embedded"
    }


# Session Endpoints
@app.post(
    "/api/session/start",
    response_model=SessionStartResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Session"]
)
async def start_session(request: SessionStartRequest):
    """
    Yeni chat oturumu başlat
    
    Kullanıcı email ve username ile yeni bir chat_id oluşturur.
    Mesajlar session içinde embedded olarak saklanır.
    """
    try:
        session = await chat_service.create_session(
            email=request.email,
            username=request.username,
            language=request.language
        )
        
        # Hoş geldin mesajını seçilen dile çevir
        from app.services.translation_service import translation_service
        
        welcome_message = settings.WELCOME_MESSAGE
        if session.language != "tr":
            welcome_message = await translation_service.translate_from_turkish(
                settings.WELCOME_MESSAGE,
                session.language
            )
        
        return SessionStartResponse(
            chat_id=session.chat_id,
            email=session.email,
            username=session.username,
            language=session.language,
            message=welcome_message
        )
        
    except Exception as e:
        logger.error(f"Session başlatma hatası: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Oturum oluşturulamadı: {str(e)}"
        )


@app.get(
    "/api/session/{chat_id}",
    tags=["Session"]
)
async def get_session(chat_id: str):
    """Oturum bilgilerini al"""
    try:
        session = await chat_service.get_session(chat_id)
        
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Oturum bulunamadı"
            )
        
        return {
            "chat_id": session.chat_id,
            "email": session.email,
            "username": session.username,
            "message_count": session.message_count,
            "created_at": session.created_at,
            "last_activity": session.last_activity,
            "is_active": session.is_active
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Session getirme hatası: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Oturum bilgileri alınamadı"
        )


# Chat Endpoints
@app.post(
    "/api/chat",
    response_model=ChatResponse,
    tags=["Chat"]
)
async def send_message(request: ChatRequest):
    """
    Mesaj gönder ve cevap al
    
    Mesajlar session içinde embedded olarak saklanır.
    Tek bir document update işlemi ile tüm chat güncellenir.
    """
    try:
        result = await chat_service.handle_chat(
            chat_id=request.chat_id,
            user_message=request.message
        )
        
        return ChatResponse(**result)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Chat hatası: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Mesaj işlenemedi"
        )


@app.get(
    "/api/chat/history/{chat_id}",
    response_model=ChatHistoryResponse,
    tags=["Chat"]
)
async def get_chat_history(chat_id: str, limit: int = None):
    """
    Sohbet geçmişini al
    
    Tüm mesajlar session içinde embedded olduğu için
    tek bir query ile tüm geçmiş gelir (çok hızlı!)
    """
    try:
        # Session kontrolü
        session = await chat_service.get_session(chat_id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Oturum bulunamadı"
            )
        
        # Mesajları al
        messages = await chat_service.get_chat_history(chat_id, limit=limit)
        
        # Response formatına çevir
        message_list = [
            MessageHistory(
                message_id=f"{chat_id}_{idx}",
                role=msg.role,
                content=msg.content,
                timestamp=msg.timestamp,
                was_from_database=msg.was_from_database,
                similarity_score=msg.similarity_score
            )
            for idx, msg in enumerate(messages)
        ]
        
        return ChatHistoryResponse(
            chat_id=chat_id,
            messages=message_list,
            total_messages=len(message_list)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Geçmiş alma hatası: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Sohbet geçmişi alınamadı"
        )


# Error Handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """HTTP hata yakalayıcı"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Genel hata yakalayıcı"""
    logger.error(f"Beklenmeyen hata: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Bir hata oluştu",
            "detail": str(exc) if settings.DEBUG else "Lütfen daha sonra tekrar deneyin"
        }
    )


# Socket.io yapılandırması
sio = socketio.AsyncServer(
    cors_allowed_origins=[
        "https://242dijital.com",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173"
    ],
    async_mode='asgi',
    logger=True,
    engineio_logger=True
)

# Socket.io event handlers
@sio.event
async def connect(sid, environ):
    """Client bağlandığında"""
    logger.info(f"✅ Client bağlandı: {sid}")

@sio.event
async def disconnect(sid):
    """Client bağlantısı kesildiğinde"""
    logger.info(f"👋 Client ayrıldı: {sid}")

@sio.event
async def start_session(sid, data):
    """Socket.io ile session başlat"""
    try:
        email = data.get('email')
        username = data.get('username')
        language = data.get('language', 'tr')
        
        if not email or not username:
            await sio.emit('error', {'message': 'Email ve username gerekli'}, room=sid)
            return
        
        session = await chat_service.create_session(
            email=email,
            username=username,
            language=language
        )
        
        # Hoş geldin mesajını seçilen dile çevir
        from app.services.translation_service import translation_service
        
        welcome_message = settings.WELCOME_MESSAGE
        if session.language != "tr":
            welcome_message = await translation_service.translate_from_turkish(
                settings.WELCOME_MESSAGE,
                session.language
            )
        
        # Session bilgilerini client'a gönder
        await sio.emit('session_started', {
            'chat_id': session.chat_id,
            'email': session.email,
            'username': session.username,
            'language': session.language,
            'message': welcome_message
        }, room=sid)
        
        # Chat ID'yi session'a kaydet
        await sio.save_session(sid, {'chat_id': session.chat_id})
        
    except Exception as e:
        logger.error(f"Socket session başlatma hatası: {e}")
        await sio.emit('error', {'message': f'Oturum oluşturulamadı: {str(e)}'}, room=sid)

@sio.event
async def send_message(sid, data):
    """Socket.io ile mesaj gönder"""
    try:
        # Session'dan chat_id al
        session_data = await sio.get_session(sid)
        chat_id = session_data.get('chat_id') or data.get('chat_id')
        
        if not chat_id:
            await sio.emit('error', {'message': 'Geçersiz chat_id'}, room=sid)
            return
        
        message = data.get('message', '').strip()
        if not message:
            await sio.emit('error', {'message': 'Mesaj boş olamaz'}, room=sid)
            return
        
        # Typing indicator gönder
        await sio.emit('typing', {'is_typing': True}, room=sid)
        
        # Chat işlemini yap
        result = await chat_service.handle_chat(
            chat_id=chat_id,
            user_message=message
        )
        
        # Typing indicator'ı kapat
        await sio.emit('typing', {'is_typing': False}, room=sid)
        
        # Cevabı gönder
        timestamp = result['timestamp']
        if hasattr(timestamp, 'isoformat'):
            timestamp_str = timestamp.isoformat()
        else:
            timestamp_str = str(timestamp)
        
        await sio.emit('message_received', {
            'chat_id': chat_id,
            'user_message': message,
            'assistant_message': result['assistant_message'],
            'timestamp': timestamp_str,
            'was_from_database': result['was_from_database'],
            'similarity_score': result.get('similarity_score')
        }, room=sid)
        
    except ValueError as e:
        await sio.emit('error', {'message': str(e)}, room=sid)
    except Exception as e:
        logger.error(f"Socket mesaj gönderme hatası: {e}")
        await sio.emit('error', {'message': 'Mesaj işlenemedi'}, room=sid)
        await sio.emit('typing', {'is_typing': False}, room=sid)

@sio.event
async def get_history(sid, data):
    """Socket.io ile chat geçmişini al"""
    try:
        session_data = await sio.get_session(sid)
        chat_id = session_data.get('chat_id') or data.get('chat_id')
        
        if not chat_id:
            await sio.emit('error', {'message': 'Geçersiz chat_id'}, room=sid)
            return
        
        # Mesajları al
        messages = await chat_service.get_chat_history(chat_id, limit=data.get('limit'))
        
        # Response formatına çevir
        message_list = []
        for idx, msg in enumerate(messages):
            timestamp = msg.timestamp
            if hasattr(timestamp, 'isoformat'):
                timestamp_str = timestamp.isoformat()
            else:
                timestamp_str = str(timestamp)
            
            message_list.append({
                'message_id': f"{chat_id}_{idx}",
                'role': msg.role,
                'content': msg.content,
                'timestamp': timestamp_str,
                'was_from_database': msg.was_from_database,
                'similarity_score': msg.similarity_score
            })
        
        await sio.emit('history_received', {
            'chat_id': chat_id,
            'messages': message_list,
            'total_messages': len(message_list)
        }, room=sid)
        
    except Exception as e:
        logger.error(f"Socket geçmiş alma hatası: {e}")
        await sio.emit('error', {'message': 'Geçmiş alınamadı'}, room=sid)

# Socket.io ASGI app
socketio_app = socketio.ASGIApp(sio, app)

# Frontend'i serve et
try:
    app.mount("/static", StaticFiles(directory="frontend"), name="static")
except Exception:
    logger.warning("Frontend klasörü bulunamadı")


if __name__ == "__main__":
    import uvicorn
    # Socket.io ile birlikte çalışması için socketio_app kullan
    uvicorn.run(
        socketio_app,
        host="127.0.0.1",
        port=8000,
        reload=settings.DEBUG
    )

