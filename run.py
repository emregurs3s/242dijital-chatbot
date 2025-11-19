"""
Chatbot Uygulamasını Başlatma Scripti
"""

import uvicorn
from app.config import settings

if __name__ == "__main__":
    print("=" * 60)
    print(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    print("=" * 60)
    print()
    print("🚀 Sunucu başlatılıyor...")
    print(f"📍 http://127.0.0.1:8000")
    print(f"📚 API Docs: http://127.0.0.1:8000/docs")
    print()
    print("⌨️  Durdurmak için CTRL+C")
    print("=" * 60)
    print()
    
    # Socket.io ile birlikte çalışması için socketio_app kullan
    # Reload modunda import string kullanılamaz, bu yüzden reload'u devre dışı bırakıyoruz
    # veya doğrudan socketio_app'i import ediyoruz
    from app.main import socketio_app
    
    # Reload özelliği Socket.io ile uyumlu değil, bu yüzden devre dışı bırakıyoruz
    # Manuel reload için: CTRL+C ile durdurup tekrar başlatın
    use_reload = False  # Socket.io ile reload çalışmıyor
    
    uvicorn.run(
        socketio_app,
        host="127.0.0.1",
        port=8000,
        reload=use_reload,
        log_level="info"
    )

