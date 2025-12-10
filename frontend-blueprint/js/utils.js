// Utility functions and helpers

// API Configuration
const API_BASE_URL = '';  // Same origin since frontend is served by backend
const WS_BASE_URL = '';   // Same origin WebSocket
const API_ENDPOINTS = {
    ai: {
        generate: '/api/ai/generate',
        uploadDocument: '/api/ai/upload-document',
        models: '/api/ai/models'
    }
};

// API Client
class ApiClient {
    async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    async get(endpoint, params = {}) {
        const queryString = new URLSearchParams(params).toString();
        const url = queryString ? `${endpoint}?${queryString}` : endpoint;
        return this.request(url, { method: 'GET' });
    }

    async post(endpoint, data = {}) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }

    async uploadFile(endpoint, file) {
        const formData = new FormData();
        formData.append('file', file);

        const url = `${API_BASE_URL}${endpoint}`;
        const config = {
            method: 'POST',
            body: formData
        };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('File upload failed:', error);
            throw error;
        }
    }

    // Health check
    async healthCheck() {
        return this.get('/health');
    }

    // Generate blueprint
    async generateBlueprint(request) {
        return this.post(API_ENDPOINTS.ai.generate, request);
    }

    // Improve prompt
    async improvePrompt(prompt) {
        return this.post('/enhance-prompt', { prompt });
    }

    // Upload document
    async uploadDocument(file) {
        return this.uploadFile(API_ENDPOINTS.ai.uploadDocument, file);
    }

    // Get available models
    async getModels() {
        return this.get(API_ENDPOINTS.ai.models);
    }
}

// Socket.IO Client Wrapper
class WebSocketClient {
    constructor(url) {
        this.url = url;
        this.socket = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectInterval = 1000;
        this.messageHandlers = new Map();
        this.connectionHandlers = new Set();
        this.connected = false;
    }

    connect() {
        try {
            // Load Socket.IO script if not already loaded
            if (typeof io === 'undefined') {
                this.loadSocketIOScript(() => this.initializeSocket());
            } else {
                this.initializeSocket();
            }
        } catch (error) {
            console.error('Failed to connect Socket.IO:', error);
            this.attemptReconnect();
        }
    }

    loadSocketIOScript(callback) {
        const script = document.createElement('script');
        script.src = 'js/socket.io.min.js';
        script.onload = callback;
        script.onerror = () => {
            console.error('Failed to load Socket.IO script');
            this.attemptReconnect();
        };
        document.head.appendChild(script);
    }

    initializeSocket() {
        if (typeof io === 'undefined') {
            console.error('Socket.IO library not loaded');
            return;
        }

        this.socket = io(this.url, {
            transports: ['websocket', 'polling'],
            upgrade: true,
            rememberUpgrade: true,
            forceNew: true
        });

        this.socket.on('connect', () => {
            console.log('Socket.IO connected:', this.socket.id);
            this.connected = true;
            this.reconnectAttempts = 0;
            this.notifyConnectionHandlers(true);
        });

        this.socket.on('disconnect', (reason) => {
            console.log('Socket.IO disconnected:', reason);
            this.connected = false;
            this.notifyConnectionHandlers(false);
            
            if (reason === 'io server disconnect') {
                // The disconnection was initiated by the server, reconnect manually
                this.attemptReconnect();
            }
        });

        this.socket.on('connect_error', (error) => {
            console.error('Socket.IO connection error:', error);
            this.connected = false;
            this.notifyConnectionHandlers(false);
            this.attemptReconnect();
        });

        this.socket.on('reconnect', (attemptNumber) => {
            console.log(`Socket.IO reconnected after ${attemptNumber} attempts`);
            this.connected = true;
            this.reconnectAttempts = 0;
            this.notifyConnectionHandlers(true);
        });

        this.socket.on('reconnect_error', (error) => {
            console.error('Socket.IO reconnection error:', error);
        });

        // Handle custom events
        this.socket.on('connection_status', (data) => {
            console.log('Connection status:', data);
        });

        this.socket.on('generation_update', (data) => {
            this.handleMessage(data);
        });

        this.socket.on('pong', (data) => {
            console.log('Socket.IO pong received:', data);
        });

        this.socket.on('user_disconnected', (data) => {
            console.log('User disconnected:', data);
        });

        // Send periodic ping to keep connection alive
        setInterval(() => {
            if (this.connected) {
                this.send('ping', { timestamp: Date.now() });
            }
        }, 30000);
    }

    handleMessage(data) {
        const handler = this.messageHandlers.get(data.type || 'generation_update');
        if (handler) {
            handler(data);
        } else {
            console.log('Unhandled Socket.IO message:', data);
        }
    }

    onMessage(type, handler) {
        this.messageHandlers.set(type, handler);
    }

    onConnection(handler) {
        this.connectionHandlers.add(handler);
    }

    send(event, data) {
        if (this.socket && this.connected) {
            this.socket.emit(event, data);
        } else {
            console.warn('Socket.IO not connected, cannot send message');
        }
    }

    notifyConnectionHandlers(connected) {
        this.connectionHandlers.forEach(handler => handler(connected));
    }

    attemptReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
            setTimeout(() => this.connect(), this.reconnectInterval);
        } else {
            console.error('Max reconnection attempts reached');
        }
    }

    disconnect() {
        if (this.socket) {
            this.socket.disconnect();
            this.socket = null;
        }
        this.connected = false;
    }

    isConnected() {
        return this.connected;
    }
}

// Global instances
const wsClient = new WebSocketClient(WS_BASE_URL);
const api = new ApiClient();

// Utility Functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);

    if (days > 7) {
        return date.toLocaleDateString();
    } else if (days > 0) {
        return `${days} day${days > 1 ? 's' : ''} ago`;
    } else if (hours > 0) {
        return `${hours} hour${hours > 1 ? 's' : ''} ago`;
    } else if (minutes > 0) {
        return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    } else {
        return 'Just now';
    }
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function sanitizeInput(input) {
    const div = document.createElement('div');
    div.textContent = input;
    return div.innerHTML;
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Markdown utilities
function parseMarkdown(markdown) {
    // Basic markdown parsing
    let html = markdown;

    // Headers
    html = html.replace(/^### (.*$)/gim, '<h3>$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2>$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1>$1</h1>');

    // Bold
    html = html.replace(/\*\*(.*)\*\*/gim, '<strong>$1</strong>');

    // Italic
    html = html.replace(/\*(.*)\*/gim, '<em>$1</em>');

    // Code
    html = html.replace(/`([^`]+)`/gim, '<code>$1</code>');

    // Links
    html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/gim, '<a href="$2" target="_blank">$1</a>');

    // Line breaks
    html = html.replace(/\n/gim, '<br>');

    return html;
}

// Toast notification system
class ToastManager {
    constructor() {
        this.container = null;
        this.toasts = new Map();
        this.init();
    }

    init() {
        this.container = document.createElement('div');
        this.container.className = 'toast-container';
        document.body.appendChild(this.container);
    }

    show(message, type = 'info', options = {}) {
        const id = generateId();
        const toast = this.createToast(id, message, type, options);
        
        this.container.appendChild(toast);
        this.toasts.set(id, toast);

        // Trigger animation
        setTimeout(() => toast.classList.add('show'), 10);

        // Auto remove
        const duration = options.duration || 5000;
        setTimeout(() => this.remove(id), duration);

        return id;
    }

    remove(id) {
        const toast = this.toasts.get(id);
        if (toast) {
            toast.classList.remove('show');
            setTimeout(() => {
                if (toast.parentNode) {
                    toast.parentNode.removeChild(toast);
                }
                this.toasts.delete(id);
            }, 300);
        }
    }

    createToast(id, message, type, options) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.dataset.toastId = id;

        const icon = this.getIcon(type);
        const title = options.title || this.getTitle(type);

        toast.innerHTML = `
            <div class="toast-icon">${icon}</div>
            <div class="toast-content">
                <div class="toast-title">${title}</div>
                <div class="toast-message">${message}</div>
            </div>
            <button class="toast-close" onclick="toastManager.remove('${id}')">&times;</button>
        `;

        // Add styles if not already added
        if (!document.getElementById('toast-styles')) {
            const style = document.createElement('style');
            style.id = 'toast-styles';
            style.textContent = `
                .toast-container {
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    z-index: 2000;
                    display: flex;
                    flex-direction: column;
                    gap: 0.5rem;
                }
                
                .toast {
                    background: white;
                    border-radius: 0.5rem;
                    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
                    padding: 1rem;
                    min-width: 300px;
                    max-width: 400px;
                    display: flex;
                    align-items: flex-start;
                    gap: 0.75rem;
                    transform: translateX(100%);
                    opacity: 0;
                    transition: all 0.3s ease;
                    border-left: 4px solid #3b82f6;
                }
                
                .toast.show {
                    transform: translateX(0);
                    opacity: 1;
                }
                
                .toast.success { border-left-color: #10b981; }
                .toast.error { border-left-color: #ef4444; }
                .toast.warning { border-left-color: #f59e0b; }
                .toast.info { border-left-color: #3b82f6; }
                
                .toast-icon {
                    font-size: 1.5rem;
                    flex-shrink: 0;
                }
                
                .toast-content {
                    flex: 1;
                }
                
                .toast-title {
                    font-weight: 600;
                    color: #1e293b;
                    margin-bottom: 0.25rem;
                }
                
                .toast-message {
                    color: #64748b;
                    font-size: 0.9rem;
                }
                
                .toast-close {
                    background: none;
                    border: none;
                    font-size: 1.2rem;
                    cursor: pointer;
                    color: #94a3b8;
                    padding: 0;
                    width: 20px;
                    height: 20px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }
                
                .toast-close:hover {
                    color: #64748b;
                }
            `;
            document.head.appendChild(style);
        }

        return toast;
    }

    getIcon(type) {
        const icons = {
            success: '✅',
            error: '❌',
            warning: '⚠️',
            info: 'ℹ️'
        };
        return icons[type] || icons.info;
    }

    getTitle(type) {
        const titles = {
            success: 'Success',
            error: 'Error',
            warning: 'Warning',
            info: 'Info'
        };
        return titles[type] || titles.info;
    }
}

// Convenience methods
ToastManager.prototype.success = function(message, options) {
    return this.show(message, 'success', options);
};

ToastManager.prototype.error = function(message, options) {
    return this.show(message, 'error', options);
};

ToastManager.prototype.warning = function(message, options) {
    return this.show(message, 'warning', options);
};

ToastManager.prototype.info = function(message, options) {
    return this.show(message, 'info', options);
};

// Global instances
const toastManager = new ToastManager();

// Error handling
function handleError(error, context = 'Unknown') {
    console.error(`Error in ${context}:`, error);
    const message = error.message || 'An unexpected error occurred';
    toastManager.error(message, { title: `${context} Error` });
}

// Loading state management
function setLoading(loading, message = 'Loading...') {
    const loadingElements = document.querySelectorAll('.loading');
    loadingElements.forEach(el => {
        if (loading) {
            el.classList.add('active');
            el.textContent = message;
        } else {
            el.classList.remove('active');
        }
    });
}

// Make everything globally available
window.utils = {
    debounce,
    generateId,
    formatDate,
    formatFileSize,
    sanitizeInput,
    escapeHtml,
    parseMarkdown,
    handleError,
    setLoading
};

window.api = api;
window.wsClient = wsClient;
window.toastManager = toastManager;
