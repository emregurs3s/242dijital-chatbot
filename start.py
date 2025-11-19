"""
Production Başlatma Scripti - Render için
Socket.io desteği ile
"""

import uvicorn
import os

if __name__ == "__main__":
    # Render'dan gelen PORT environment variable'ını kullan
    port = int(os.getenv("PORT", 8000))
    
    print("=" * 60)
    print("  242 Dijital Chatbot API - Production")
    print("=" * 60)
    print()
    print(f"🚀 Sunucu başlatılıyor... Port: {port}")
    print(f"🌍 Environment: {os.getenv('ENVIRONMENT', 'production')}")
    print()
    
    # Socket.io ASGI app'i kullan
    from app.main import socketio_app
    
    uvicorn.run(
        socketio_app,  # Socket.io desteği için socketio_app kullan
        host="0.0.0.0",  # Render için 0.0.0.0 gerekli
        port=port,
        reload=False,  # Production'da reload kapalı
        log_level="info",
        access_log=True
    )
