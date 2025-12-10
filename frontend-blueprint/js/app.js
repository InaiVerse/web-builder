// Enhanced main application with beautiful animations and initialization
class App {
    constructor() {
        this.isInitialized = false;
        this.sections = {
            input: document.getElementById('inputSection'),
            loading: document.getElementById('loadingSection'),
            editor: document.getElementById('editorSection'),
            success: document.getElementById('successSection')
        };
        this.init();
    }

    async init() {
        try {
            // Show loading state
            this.showInitialLoading();
            
            // Initialize components
            await this.initializeComponents();
            
            // Check API health
            await this.checkAPIHealth();
            
            // Setup global event listeners
            this.setupGlobalListeners();
            
            // Initialize animations
            this.initializeAnimations();
            
            // Show main interface
            this.showMainInterface();
            
            this.isInitialized = true;
            console.log('🚀 Application initialized successfully');
            
        } catch (error) {
            console.error('❌ Failed to initialize application:', error);
            this.showErrorState(error);
        }
    }

    showInitialLoading() {
        // Create beautiful loading screen
        const loadingHTML = `
            <div id="initialLoading" style="
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                z-index: 9999;
                color: white;
            ">
                <div style="font-size: 4rem; margin-bottom: 1rem; animation: bounce 2s infinite;">📋</div>
                <h1 style="font-size: 2.5rem; font-weight: 800; margin-bottom: 0.5rem;">Blueprint Generator</h1>
                <p style="font-size: 1.2rem; opacity: 0.9;">Initializing your AI-powered workspace...</p>
                <div style="
                    width: 60px;
                    height: 4px;
                    background: rgba(255, 255, 255, 0.3);
                    border-radius: 2px;
                    margin-top: 2rem;
                    overflow: hidden;
                ">
                    <div style="
                        width: 100%;
                        height: 100%;
                        background: white;
                        border-radius: 2px;
                        animation: loading 1.5s ease-in-out infinite;
                    "></div>
                </div>
            </div>
            <style>
                @keyframes bounce {
                    0%, 100% { transform: translateY(0); }
                    50% { transform: translateY(-20px); }
                }
                @keyframes loading {
                    0% { transform: translateX(-100%); }
                    100% { transform: translateX(100%); }
                }
            </style>
        `;
        
        document.body.insertAdjacentHTML('beforeend', loadingHTML);
    }

    async initializeComponents() {
        // Simulate component initialization with delays for better UX
        await this.delay(800);
        console.log('📦 Components loaded');
        
        await this.delay(500);
        console.log('🎨 UI components ready');
        
        await this.delay(500);
        console.log('🔌 Socket.IO connection preparing');
    }

    async checkAPIHealth() {
        try {
            const response = await api.healthCheck();
            console.log('✅ API Health Check:', response);
            
            if (response.status === 'healthy') {
                toastManager.success('🎉 Backend connected successfully!', { duration: 2000 });
            } else {
                throw new Error('Backend health check failed');
            }
        } catch (error) {
            console.warn('⚠️ Backend not available:', error);
            toastManager.warning('⚠️ Backend not available. Some features may be limited.', { duration: 5000 });
        }
    }

    setupGlobalListeners() {
        // Handle keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + Enter to generate
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                const generateBtn = document.getElementById('generateBtn');
                if (generateBtn && !generateBtn.disabled) {
                    generateBtn.click();
                }
            }
            
            // Escape to cancel
            if (e.key === 'Escape') {
                const loadingSection = this.sections.loading;
                if (loadingSection && loadingSection.style.display !== 'none') {
                    // Could implement cancel functionality here
                    console.log('Cancel requested');
                }
            }
        });

        // Handle visibility change
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                console.log('🔒 Application hidden');
            } else {
                console.log('👁️ Application visible');
                // Could refresh data here
            }
        });

        // Handle window resize
        let resizeTimeout;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimeout);
            resizeTimeout = setTimeout(() => {
                console.log('📐 Window resized');
                // Could adjust layout here
            }, 250);
        });

        // Handle before unload
        window.addEventListener('beforeunload', (e) => {
            // Check if there's unsaved work
            const contentInput = document.getElementById('contentInput');
            const aiManager = window.aiManager;
            if (contentInput && aiManager && contentInput.value !== aiManager.originalContent) {
                e.preventDefault();
                e.returnValue = 'You have unsaved changes. Are you sure you want to leave?';
            }
        });
    }

    initializeAnimations() {
        // Add entrance animations to elements
        const animateElements = () => {
            const elements = document.querySelectorAll('.input-section, .btn, .option-group, .file-upload');
            elements.forEach((el, index) => {
                el.style.opacity = '0';
                el.style.transform = 'translateY(20px)';
                el.style.animation = `fadeInUp 0.6s ease-out ${index * 0.1}s forwards`;
            });
        };

        // Add hover effects to buttons
        const buttons = document.querySelectorAll('.btn');
        buttons.forEach(btn => {
            btn.addEventListener('mouseenter', (e) => {
                if (!btn.disabled) {
                    btn.style.transform = 'translateY(-2px)';
                }
            });
            
            btn.addEventListener('mouseleave', (e) => {
                btn.style.transform = 'translateY(0)';
            });
        });

        // Add ripple effect to buttons
        buttons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const ripple = document.createElement('span');
                const rect = btn.getBoundingClientRect();
                const size = Math.max(rect.width, rect.height);
                const x = e.clientX - rect.left - size / 2;
                const y = e.clientY - rect.top - size / 2;
                
                ripple.style.cssText = `
                    position: absolute;
                    width: ${size}px;
                    height: ${size}px;
                    left: ${x}px;
                    top: ${y}px;
                    background: rgba(255, 255, 255, 0.3);
                    border-radius: 50%;
                    transform: scale(0);
                    animation: ripple 0.6s ease-out;
                    pointer-events: none;
                `;
                
                btn.style.position = 'relative';
                btn.style.overflow = 'hidden';
                btn.appendChild(ripple);
                
                setTimeout(() => ripple.remove(), 600);
            });
        });

        // Add ripple animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes ripple {
                to {
                    transform: scale(4);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);

        // Trigger animations after a short delay
        setTimeout(animateElements, 100);
    }

    showMainInterface() {
        // Remove initial loading
        const initialLoading = document.getElementById('initialLoading');
        if (initialLoading) {
            initialLoading.style.opacity = '0';
            initialLoading.style.transition = 'opacity 0.5s ease-out';
            setTimeout(() => initialLoading.remove(), 500);
        }

        // Show input section with animation
        if (this.sections.input) {
            this.sections.input.style.display = 'block';
            this.sections.input.style.opacity = '0';
            this.sections.input.style.transform = 'translateY(30px)';
            
            setTimeout(() => {
                this.sections.input.style.transition = 'all 0.8s ease-out';
                this.sections.input.style.opacity = '1';
                this.sections.input.style.transform = 'translateY(0)';
            }, 100);
        }

        // Focus on prompt input
        setTimeout(() => {
            const promptInput = document.getElementById('promptInput');
            if (promptInput) {
                promptInput.focus();
            }
        }, 1000);

        // Show welcome message
        setTimeout(() => {
            toastManager.info('👋 Welcome! Start by writing a prompt or uploading a document.', { duration: 4000 });
        }, 1500);
    }

    showErrorState(error) {
        // Remove initial loading
        const initialLoading = document.getElementById('initialLoading');
        if (initialLoading) {
            initialLoading.remove();
        }

        // Show error state
        const errorHTML = `
            <div id="errorState" style="
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                z-index: 9999;
                color: white;
                text-align: center;
                padding: 2rem;
            ">
                <div style="font-size: 4rem; margin-bottom: 1rem;">😞</div>
                <h1 style="font-size: 2.5rem; font-weight: 800; margin-bottom: 1rem;">Oops! Something went wrong</h1>
                <p style="font-size: 1.2rem; margin-bottom: 2rem; max-width: 600px;">
                    We encountered an error while starting the application. Please refresh the page or check your connection.
                </p>
                <button onclick="window.location.reload()" style="
                    background: white;
                    color: #e53e3e;
                    border: none;
                    padding: 1rem 2rem;
                    border-radius: 8px;
                    font-size: 1.1rem;
                    font-weight: 600;
                    cursor: pointer;
                    transition: transform 0.2s;
                " onmouseover="this.style.transform='scale(1.05)'" onmouseout="this.style.transform='scale(1)'">
                    🔄 Refresh Page
                </button>
            </div>
        `;
        
        document.body.insertAdjacentHTML('beforeend', errorHTML);
    }

    // Utility methods
    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    // Public methods for other modules to use
    showSection(sectionName) {
        Object.values(this.sections).forEach(section => {
            if (section) section.style.display = 'none';
        });
        
        if (this.sections[sectionName]) {
            this.sections[sectionName].style.display = 'block';
            this.sections[sectionName].scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    }

    hideAllSections() {
        Object.values(this.sections).forEach(section => {
            if (section) section.style.display = 'none';
        });
    }
}

// Enhanced error handling
window.addEventListener('error', (e) => {
    console.error('🚨 JavaScript Error:', e.error);
    toastManager.error('⚠️ An unexpected error occurred', { duration: 5000 });
});

window.addEventListener('unhandledrejection', (e) => {
    console.error('🚨 Unhandled Promise Rejection:', e.reason);
    toastManager.error('⚠️ A network error occurred', { duration: 5000 });
});

// Initialize application when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.app = new App();
    });
} else {
    window.app = new App();
}

// Performance monitoring
if ('performance' in window) {
    window.addEventListener('load', () => {
        setTimeout(() => {
            const perfData = performance.getEntriesByType('navigation')[0];
            console.log(`📊 Page load time: ${Math.round(perfData.loadEventEnd - perfData.loadEventStart)}ms`);
        }, 0);
    });
}

// Service Worker registration (for future PWA functionality)
if ('serviceWorker' in navigator) {
    // Future: Register service worker for offline functionality
    console.log('🔧 Service Worker support detected');
}
