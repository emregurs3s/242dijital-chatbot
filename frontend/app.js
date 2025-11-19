/**
 * Professional AI Chatbot - Frontend JavaScript
 * Socket.io ile gerçek zamanlı iletişim
 */

class ChatApp {
    constructor() {
        this.chatId = null;
        this.username = null;
        this.email = null;
        this.apiUrl = window.location.origin;
        this.socket = null;
        
        this.elements = {
            loginModal: document.getElementById('loginModal'),
            chatInterface: document.getElementById('chatInterface'),
            loginForm: document.getElementById('loginForm'),
            messageForm: document.getElementById('messageForm'),
            messageInput: document.getElementById('messageInput'),
            messagesContainer: document.getElementById('messagesContainer'),
            sendBtn: document.getElementById('sendBtn'),
            logoutBtn: document.getElementById('logoutBtn'),
            headerUsername: document.getElementById('headerUsername'),
            charCount: document.getElementById('charCount')
        };
        
        this.init();
    }
    
    init() {
        // Socket.io bağlantısını başlat
        this.initSocket();
        
        // Event listeners
        this.elements.loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        this.elements.messageForm.addEventListener('submit', (e) => this.handleSendMessage(e));
        this.elements.logoutBtn.addEventListener('click', () => this.handleLogout());
        this.elements.messageInput.addEventListener('input', () => this.updateCharCount());
        this.elements.messageInput.addEventListener('keydown', (e) => this.handleKeyDown(e));
        
        // Session'ı kontrol et
        this.checkSession();
    }
    
    /**
     * Socket.io bağlantısını başlat
     */
    initSocket() {
        this.socket = io(this.apiUrl, {
            transports: ['websocket', 'polling'],
            reconnection: true,
            reconnectionDelay: 1000,
            reconnectionAttempts: 5
        });
        
        // Bağlantı event'leri
        this.socket.on('connect', () => {
            console.log('✅ Socket.io bağlantısı kuruldu');
        });
        
        this.socket.on('disconnect', () => {
            console.log('❌ Socket.io bağlantısı kesildi');
        });
        
        this.socket.on('connect_error', (error) => {
            console.error('Socket.io bağlantı hatası:', error);
        });
        
        // Session başlatıldığında
        this.socket.on('session_started', (data) => {
            this.chatId = data.chat_id;
            this.username = data.username;
            this.email = data.email;
            
            localStorage.setItem('chatId', this.chatId);
            localStorage.setItem('username', this.username);
            localStorage.setItem('email', this.email);
            
            this.showChatInterface();
            this.addMessage('assistant', data.message, false);
            this.showLoading(false);
        });
        
        // Mesaj alındığında
        this.socket.on('message_received', (data) => {
            this.hideTypingIndicator();
            this.addMessage(
                'assistant',
                data.assistant_message,
                data.was_from_database,
                data.similarity_score
            );
        });
        
        // Typing indicator (Socket.io'dan geliyor, manuel göstermeye gerek yok)
        this.socket.on('typing', (data) => {
            if (data.is_typing) {
                // Eğer zaten typing indicator varsa tekrar ekleme
                const existing = this.elements.messagesContainer.querySelector('.typing-message');
                if (!existing) {
                    this.showTypingIndicator();
                }
            } else {
                this.hideTypingIndicator();
            }
        });
        
        // Hata mesajları
        this.socket.on('error', (data) => {
            console.error('Socket.io hatası:', data.message);
            this.showError(data.message || 'Bir hata oluştu');
            this.hideTypingIndicator();
            this.showLoading(false);
        });
        
        // Geçmiş alındığında
        this.socket.on('history_received', (data) => {
            const welcomeMsg = this.elements.messagesContainer.querySelector('.welcome-message');
            if (welcomeMsg) welcomeMsg.remove();
            
            data.messages.forEach(msg => {
                this.addMessage(
                    msg.role,
                    msg.content,
                    msg.was_from_database,
                    msg.similarity_score,
                    false // animasyon yok
                );
            });
        });
    }
    
    /**
     * Mevcut session'ı kontrol et
     */
    checkSession() {
        const savedChatId = localStorage.getItem('chatId');
        const savedUsername = localStorage.getItem('username');
        const savedEmail = localStorage.getItem('email');
        
        if (savedChatId && savedUsername && savedEmail) {
            this.chatId = savedChatId;
            this.username = savedUsername;
            this.email = savedEmail;
            this.showChatInterface();
            this.loadChatHistory();
        }
    }
    
    /**
     * Login işlemi (Socket.io ile)
     */
    async handleLogin(e) {
        e.preventDefault();
        
        const formData = new FormData(this.elements.loginForm);
        const username = formData.get('username').trim();
        const email = formData.get('email').trim();
        const language = formData.get('language') || 'tr';
        
        if (!username || !email) {
            this.showError('Lütfen tüm alanları doldurun');
            return;
        }
        
        if (!this.socket || !this.socket.connected) {
            this.showError('Sunucuya bağlanılamadı. Lütfen sayfayı yenileyin.');
            return;
        }
        
        try {
            this.showLoading(true);
            
            // Socket.io ile session başlat
            this.socket.emit('start_session', {
                username,
                email,
                language
            });
            
        } catch (error) {
            console.error('Login error:', error);
            this.showError('Bir hata oluştu. Lütfen tekrar deneyin.');
            this.showLoading(false);
        }
    }
    
    /**
     * Mesaj gönder (Socket.io ile)
     */
    async handleSendMessage(e) {
        e.preventDefault();
        
        const message = this.elements.messageInput.value.trim();
        
        if (!message) return;
        
        if (!this.socket || !this.socket.connected) {
            this.showError('Sunucuya bağlanılamadı. Lütfen sayfayı yenileyin.');
            return;
        }
        
        // Kullanıcı mesajını ekle
        this.addMessage('user', message);
        
        // Input'u temizle
        this.elements.messageInput.value = '';
        this.updateCharCount();
        this.autoResizeTextarea();
        
        // Typing indicator Socket.io'dan gelecek, manuel göstermeye gerek yok
        
        try {
            // Socket.io ile mesaj gönder (typing indicator sunucudan gelecek)
            this.socket.emit('send_message', {
                chat_id: this.chatId,
                message: message
            });
            
        } catch (error) {
            console.error('Send message error:', error);
            this.hideTypingIndicator();
            this.addMessage(
                'assistant',
                'Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin.',
                false
            );
        }
    }
    
    /**
     * Chat geçmişini yükle (Socket.io ile)
     */
    async loadChatHistory() {
        if (!this.socket || !this.socket.connected) {
            // Socket bağlı değilse REST API'ye fallback
            try {
                const response = await fetch(`${this.apiUrl}/api/chat/history/${this.chatId}`);
                if (!response.ok) return;
                
                const data = await response.json();
                
                const welcomeMsg = this.elements.messagesContainer.querySelector('.welcome-message');
                if (welcomeMsg) welcomeMsg.remove();
                
                data.messages.forEach(msg => {
                    this.addMessage(
                        msg.role,
                        msg.content,
                        msg.was_from_database,
                        msg.similarity_score,
                        false
                    );
                });
            } catch (error) {
                console.error('Load history error:', error);
            }
            return;
        }
        
        try {
            // Socket.io ile geçmiş al
            this.socket.emit('get_history', {
                chat_id: this.chatId
            });
        } catch (error) {
            console.error('Load history error:', error);
        }
    }
    
    /**
     * Mesaj ekle
     */
    addMessage(role, content, fromDatabase = false, similarityScore = null, animate = true) {
        // Welcome mesajını kaldır
        const welcomeMsg = this.elements.messagesContainer.querySelector('.welcome-message');
        if (welcomeMsg) welcomeMsg.remove();
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        if (!animate) messageDiv.style.animation = 'none';
        
        let badgeHtml = '';
        if (role === 'assistant' && fromDatabase) {
            badgeHtml = `
                <span class="badge db" title="Veritabanından - Benzerlik: ${(similarityScore * 100).toFixed(0)}%">
                    📚 Hazır Cevap
                </span>
            `;
        } else if (role === 'assistant') {
            badgeHtml = `<span class="badge ai">🤖 AI Üretildi</span>`;
        }
        
        const timestamp = new Date().toLocaleTimeString('tr-TR', {
            hour: '2-digit',
            minute: '2-digit'
        });
        
        messageDiv.innerHTML = `
            <div class="message-content">
                ${this.formatMessage(content)}
            </div>
            ${role === 'assistant' ? `
                <div class="message-meta">
                    ${badgeHtml}
                    <span>${timestamp}</span>
                </div>
            ` : ''}
        `;
        
        this.elements.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }
    
    /**
     * Mesaj formatla (basit markdown desteği)
     */
    formatMessage(text) {
        return text
            .replace(/\n/g, '<br>')
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>');
    }
    
    /**
     * Typing indicator göster
     */
    showTypingIndicator() {
        const indicator = document.createElement('div');
        indicator.className = 'message assistant typing-message';
        indicator.innerHTML = `
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        `;
        
        this.elements.messagesContainer.appendChild(indicator);
        this.scrollToBottom();
    }
    
    /**
     * Typing indicator gizle
     */
    hideTypingIndicator() {
        const indicator = this.elements.messagesContainer.querySelector('.typing-message');
        if (indicator) indicator.remove();
    }
    
    /**
     * Chat arayüzünü göster
     */
    showChatInterface() {
        this.elements.loginModal.classList.add('hidden');
        this.elements.chatInterface.classList.remove('hidden');
        this.elements.headerUsername.textContent = this.username;
        this.elements.messageInput.focus();
    }
    
    /**
     * Logout işlemi
     */
    handleLogout() {
        if (!confirm('Çıkış yapmak istediğinize emin misiniz?')) return;
        
        // Socket bağlantısını kapat
        if (this.socket) {
            this.socket.disconnect();
        }
        
        localStorage.removeItem('chatId');
        localStorage.removeItem('username');
        localStorage.removeItem('email');
        
        this.chatId = null;
        this.username = null;
        this.email = null;
        
        // Socket'i yeniden başlat
        this.initSocket();
        
        this.elements.chatInterface.classList.add('hidden');
        this.elements.loginModal.classList.remove('hidden');
        this.elements.messagesContainer.innerHTML = `
            <div class="welcome-message">
                <div class="bot-avatar">
                    <svg width="32" height="32" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="24" cy="24" r="24" fill="#6366f1"/>
                        <path d="M24 32C28.4183 32 32 28.4183 32 24C32 19.5817 28.4183 16 24 16C19.5817 16 16 19.5817 16 24C16 25.6569 16.5156 27.1945 17.392 28.4616L16 32L19.5384 30.608C20.8055 31.4844 22.3431 32 24 32Z" fill="white"/>
                    </svg>
                </div>
                <div class="welcome-text">
                    <h3>Merhaba! 👋</h3>
                    <p>Size nasıl yardımcı olabilirim?</p>
                </div>
            </div>
        `;
        
        this.elements.loginForm.reset();
    }
    
    /**
     * Karakter sayacını güncelle
     */
    updateCharCount() {
        const count = this.elements.messageInput.value.length;
        this.elements.charCount.textContent = count;
        
        if (count > 1900) {
            this.elements.charCount.style.color = 'var(--error-color)';
        } else {
            this.elements.charCount.style.color = 'var(--text-light)';
        }
        
        this.autoResizeTextarea();
    }
    
    /**
     * Textarea otomatik boyutlandır
     */
    autoResizeTextarea() {
        const textarea = this.elements.messageInput;
        textarea.style.height = 'auto';
        textarea.style.height = Math.min(textarea.scrollHeight, 120) + 'px';
    }
    
    /**
     * Klavye kısayolları
     */
    handleKeyDown(e) {
        // Enter (Shift olmadan) = Gönder
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.handleSendMessage(e);
        }
    }
    
    /**
     * En alta kaydır
     */
    scrollToBottom() {
        setTimeout(() => {
            this.elements.messagesContainer.scrollTop = 
                this.elements.messagesContainer.scrollHeight;
        }, 100);
    }
    
    /**
     * Loading durumu
     */
    showLoading(loading) {
        if (loading) {
            this.elements.loginForm.classList.add('loading');
        } else {
            this.elements.loginForm.classList.remove('loading');
        }
    }
    
    /**
     * Hata göster
     */
    showError(message) {
        alert(message); // Basit alert, daha sonra toast sistemi eklenebilir
    }
}

// Uygulamayı başlat
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});

