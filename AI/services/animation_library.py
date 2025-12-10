"""
Animation Library - Modern animations and effects for websites

Provides ready-to-use CSS animations and JavaScript utilities for:
- Scroll animations (Intersection Observer)
- Hover effects
- Gradient animations
- Micro-interactions
- Loading animations
- Page transitions
"""

from typing import Dict, List


class AnimationLibrary:
    """Pre-built animations and effects library"""
    
    # CSS Animations
    CSS_ANIMATIONS = """
/* ============================================
   SCROLL ANIMATIONS
   ============================================ */

/* Fade In */
.fade-in {
    opacity: 0;
    transition: opacity 0.8s ease-out;
}

.fade-in.animate-in {
    opacity: 1;
}

/* Slide Up */
.slide-up {
    opacity: 0;
    transform: translateY(40px);
    transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.slide-up.animate-in {
    opacity: 1;
    transform: translateY(0);
}

/* Slide Left */
.slide-left {
    opacity: 0;
    transform: translateX(-40px);
    transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.slide-left.animate-in {
    opacity: 1;
    transform: translateX(0);
}

/* Slide Right */
.slide-right {
    opacity: 0;
    transform: translateX(40px);
    transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.slide-right.animate-in {
    opacity: 1;
    transform: translateX(0);
}

/* Scale In */
.scale-in {
    opacity: 0;
    transform: scale(0.9);
    transition: all 0.6s ease-out;
}

.scale-in.animate-in {
    opacity: 1;
    transform: scale(1);
}

/* Rotate In */
.rotate-in {
    opacity: 0;
    transform: rotate(-10deg) scale(0.9);
    transition: all 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}

.rotate-in.animate-in {
    opacity: 1;
    transform: rotate(0) scale(1);
}

/* Stagger Animation (for lists) */
.stagger-item {
    opacity: 0;
    transform: translateY(20px);
    transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.stagger-item.animate-in {
    opacity: 1;
    transform: translateY(0);
}

/* Add delays for stagger effect */
.stagger-item:nth-child(1) { transition-delay: 0.1s; }
.stagger-item:nth-child(2) { transition-delay: 0.2s; }
.stagger-item:nth-child(3) { transition-delay: 0.3s; }
.stagger-item:nth-child(4) { transition-delay: 0.4s; }
.stagger-item:nth-child(5) { transition-delay: 0.5s; }
.stagger-item:nth-child(6) { transition-delay: 0.6s; }


/* ============================================
   HOVER EFFECTS
   ============================================ */

/* Card Hover */
.card-hover {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.card-hover:hover {
    transform: translateY(-8px);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
}

/* Button Hover */
.btn-hover {
    position: relative;
    overflow: hidden;
    transition: all 0.3s ease;
}

.btn-hover:hover {
    transform: scale(1.05);
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
}

/* Button Ripple Effect */
.btn-ripple {
    position: relative;
    overflow: hidden;
}

.btn-ripple::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    width: 0;
    height: 0;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.5);
    transform: translate(-50%, -50%);
    transition: width 0.6s, height 0.6s;
}

.btn-ripple:active::after {
    width: 300px;
    height: 300px;
}

/* Image Hover Zoom */
.image-zoom {
    overflow: hidden;
}

.image-zoom img {
    transition: transform 0.5s cubic-bezier(0.4, 0, 0.2, 1);
}

.image-zoom:hover img {
    transform: scale(1.1);
}

/* Image Hover Overlay */
.image-overlay {
    position: relative;
    overflow: hidden;
}

.image-overlay::before {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(to top, rgba(0, 0, 0, 0.7), transparent);
    opacity: 0;
    transition: opacity 0.4s ease;
    z-index: 1;
}

.image-overlay:hover::before {
    opacity: 1;
}

/* Link Underline Animation */
.link-underline {
    position: relative;
    text-decoration: none;
}

.link-underline::after {
    content: '';
    position: absolute;
    bottom: -2px;
    left: 0;
    width: 0;
    height: 2px;
    background: currentColor;
    transition: width 0.3s ease;
}

.link-underline:hover::after {
    width: 100%;
}

/* Glow Effect */
.glow-hover {
    transition: all 0.3s ease;
}

.glow-hover:hover {
    box-shadow: 0 0 20px rgba(99, 102, 241, 0.5),
                0 0 40px rgba(99, 102, 241, 0.3);
}


/* ============================================
   GRADIENT ANIMATIONS
   ============================================ */

/* Animated Gradient Background */
@keyframes gradient-shift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.animated-gradient {
    background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
    background-size: 400% 400%;
    animation: gradient-shift 15s ease infinite;
}

/* Gradient Text */
.gradient-text {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

/* Animated Gradient Text */
@keyframes gradient-text-shift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

.animated-gradient-text {
    background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
    background-size: 400% 400%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradient-text-shift 8s ease infinite;
}


/* ============================================
   MICRO-INTERACTIONS
   ============================================ */

/* Floating Animation */
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-15px); }
}

.floating {
    animation: float 3s ease-in-out infinite;
}

/* Pulse Animation */
@keyframes pulse {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.05); opacity: 0.8; }
}

.pulse {
    animation: pulse 2s ease-in-out infinite;
}

/* Bounce Animation */
@keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}

.bounce {
    animation: bounce 1s ease infinite;
}

/* Shake Animation */
@keyframes shake {
    0%, 100% { transform: translateX(0); }
    10%, 30%, 50%, 70%, 90% { transform: translateX(-5px); }
    20%, 40%, 60%, 80% { transform: translateX(5px); }
}

.shake {
    animation: shake 0.5s ease;
}

/* Spin Animation */
@keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

.spin {
    animation: spin 1s linear infinite;
}

/* Heartbeat */
@keyframes heartbeat {
    0%, 100% { transform: scale(1); }
    10%, 30% { transform: scale(1.1); }
    20%, 40% { transform: scale(1); }
}

.heartbeat {
    animation: heartbeat 1.5s ease infinite;
}


/* ============================================
   LOADING ANIMATIONS
   ============================================ */

/* Skeleton Loading */
@keyframes skeleton-loading {
    0% { background-position: -200px 0; }
    100% { background-position: calc(200px + 100%) 0; }
}

.skeleton {
    background: linear-gradient(90deg, #f0f0f0 0px, #f8f8f8 40px, #f0f0f0 80px);
    background-size: 200px 100%;
    animation: skeleton-loading 1.5s ease-in-out infinite;
}

/* Spinner */
@keyframes spinner {
    to { transform: rotate(360deg); }
}

.spinner {
    width: 40px;
    height: 40px;
    border: 4px solid rgba(0, 0, 0, 0.1);
    border-left-color: #6366f1;
    border-radius: 50%;
    animation: spinner 1s linear infinite;
}

/* Dots Loading */
@keyframes dots-bounce {
    0%, 80%, 100% { transform: scale(0); }
    40% { transform: scale(1); }
}

.dots-loading {
    display: flex;
    gap: 8px;
}

.dots-loading span {
    width: 12px;
    height: 12px;
    background: #6366f1;
    border-radius: 50%;
    animation: dots-bounce 1.4s infinite ease-in-out both;
}

.dots-loading span:nth-child(1) { animation-delay: -0.32s; }
.dots-loading span:nth-child(2) { animation-delay: -0.16s; }


/* ============================================
   GLASSMORPHISM
   ============================================ */

.glass {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.glass-dark {
    background: rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
}


/* ============================================
   UTILITY ANIMATIONS
   ============================================ */

/* Smooth Scroll */
html {
    scroll-behavior: smooth;
}

/* Reduce Motion (Accessibility) */
@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}

/* Focus Visible (Accessibility) */
*:focus-visible {
    outline: 2px solid #6366f1;
    outline-offset: 2px;
}

/* Selection */
::selection {
    background: #6366f1;
    color: white;
}
"""

    # JavaScript for Scroll Animations
    SCROLL_ANIMATION_JS = """
// ============================================
// SCROLL ANIMATIONS (Intersection Observer)
// ============================================

const initScrollAnimations = () => {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -100px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate-in');
                
                // Unobserve after animation (performance optimization)
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Observe all elements with animation classes
    const animatedElements = document.querySelectorAll(
        '.fade-in, .slide-up, .slide-left, .slide-right, .scale-in, .rotate-in, .stagger-item'
    );

    animatedElements.forEach(el => observer.observe(el));
};

// Initialize on DOM ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initScrollAnimations);
} else {
    initScrollAnimations();
}


// ============================================
// SMOOTH SCROLL FOR ANCHOR LINKS
// ============================================

document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        const href = this.getAttribute('href');
        
        // Skip if href is just "#"
        if (href === '#') return;
        
        e.preventDefault();
        const target = document.querySelector(href);
        
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});


// ============================================
// PARALLAX SCROLL EFFECT
// ============================================

const initParallax = () => {
    const parallaxElements = document.querySelectorAll('[data-parallax]');
    
    if (parallaxElements.length === 0) return;
    
    const handleScroll = () => {
        const scrolled = window.pageYOffset;
        
        parallaxElements.forEach(el => {
            const speed = el.dataset.parallax || 0.5;
            const yPos = -(scrolled * speed);
            el.style.transform = `translateY(${yPos}px)`;
        });
    };
    
    // Throttle scroll event for performance
    let ticking = false;
    window.addEventListener('scroll', () => {
        if (!ticking) {
            window.requestAnimationFrame(() => {
                handleScroll();
                ticking = false;
            });
            ticking = true;
        }
    });
};

initParallax();


// ============================================
// COUNTER ANIMATION (for statistics)
// ============================================

const animateCounter = (element, target, duration = 2000) => {
    const start = 0;
    const increment = target / (duration / 16); // 60fps
    let current = start;
    
    const updateCounter = () => {
        current += increment;
        
        if (current < target) {
            element.textContent = Math.floor(current);
            requestAnimationFrame(updateCounter);
        } else {
            element.textContent = target;
        }
    };
    
    updateCounter();
};

// Initialize counters when they come into view
const initCounters = () => {
    const counters = document.querySelectorAll('[data-counter]');
    
    const counterObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const target = parseInt(entry.target.dataset.counter);
                animateCounter(entry.target, target);
                counterObserver.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    
    counters.forEach(counter => counterObserver.observe(counter));
};

initCounters();


// ============================================
// TYPING ANIMATION
// ============================================

const typeWriter = (element, text, speed = 100) => {
    let i = 0;
    element.textContent = '';
    
    const type = () => {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
            setTimeout(type, speed);
        }
    };
    
    type();
};

// Usage: <span data-typewriter="Hello World!"></span>
document.querySelectorAll('[data-typewriter]').forEach(el => {
    const text = el.dataset.typewriter;
    const speed = parseInt(el.dataset.speed) || 100;
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                typeWriter(entry.target, text, speed);
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });
    
    observer.observe(el);
});


// ============================================
// SCROLL PROGRESS BAR
// ============================================

const initScrollProgress = () => {
    const progressBar = document.querySelector('[data-scroll-progress]');
    if (!progressBar) return;
    
    window.addEventListener('scroll', () => {
        const windowHeight = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        const scrolled = (window.pageYOffset / windowHeight) * 100;
        progressBar.style.width = scrolled + '%';
    });
};

initScrollProgress();


// ============================================
// NAVBAR SCROLL EFFECT
// ============================================

const initNavbarScroll = () => {
    const navbar = document.querySelector('[data-navbar-scroll]');
    if (!navbar) return;
    
    let lastScroll = 0;
    
    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        
        // Add background when scrolled
        if (currentScroll > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
        
        // Hide on scroll down, show on scroll up
        if (currentScroll > lastScroll && currentScroll > 100) {
            navbar.style.transform = 'translateY(-100%)';
        } else {
            navbar.style.transform = 'translateY(0)';
        }
        
        lastScroll = currentScroll;
    });
};

initNavbarScroll();
"""

    def get_css_animations(self) -> str:
        """Get all CSS animations"""
        return self.CSS_ANIMATIONS
    
    def get_scroll_animation_js(self) -> str:
        """Get JavaScript for scroll animations"""
        return self.SCROLL_ANIMATION_JS
    
    def get_animation_classes(self) -> List[str]:
        """Get list of available animation classes"""
        return [
            'fade-in',
            'slide-up',
            'slide-left',
            'slide-right',
            'scale-in',
            'rotate-in',
            'stagger-item',
            'card-hover',
            'btn-hover',
            'btn-ripple',
            'image-zoom',
            'image-overlay',
            'link-underline',
            'glow-hover',
            'animated-gradient',
            'gradient-text',
            'animated-gradient-text',
            'floating',
            'pulse',
            'bounce',
            'shake',
            'spin',
            'heartbeat',
            'glass',
            'glass-dark'
        ]
    
    def get_animation_guide(self) -> str:
        """Get usage guide for animations"""
        return """
# Animation Library Usage Guide

## Scroll Animations
Add these classes to elements you want to animate on scroll:
- `fade-in` - Fade in effect
- `slide-up` - Slide up from bottom
- `slide-left` - Slide in from left
- `slide-right` - Slide in from right
- `scale-in` - Scale up effect
- `rotate-in` - Rotate and scale effect

Example:
```html
<div class="fade-in">This will fade in on scroll</div>
<h2 class="slide-up">This will slide up</h2>
```

## Hover Effects
- `card-hover` - Lift and shadow on hover
- `btn-hover` - Scale and shadow on hover
- `btn-ripple` - Ripple effect on click
- `image-zoom` - Zoom image on hover
- `image-overlay` - Show overlay on hover
- `link-underline` - Animated underline
- `glow-hover` - Glow effect on hover

Example:
```html
<div class="card card-hover">Hover me!</div>
<button class="btn btn-ripple">Click me!</button>
```

## Gradient Effects
- `animated-gradient` - Animated gradient background
- `gradient-text` - Gradient text
- `animated-gradient-text` - Animated gradient text

Example:
```html
<div class="animated-gradient">Animated background</div>
<h1 class="gradient-text">Gradient text</h1>
```

## Micro-Interactions
- `floating` - Floating animation
- `pulse` - Pulse effect
- `bounce` - Bounce effect
- `shake` - Shake effect
- `spin` - Spin animation
- `heartbeat` - Heartbeat effect

Example:
```html
<button class="floating">Floating button</button>
<div class="pulse">Pulsing element</div>
```

## Glassmorphism
- `glass` - Light glass effect
- `glass-dark` - Dark glass effect

Example:
```html
<div class="glass p-6 rounded-lg">Glass card</div>
```

## Special Features

### Counter Animation
```html
<span data-counter="1000">0</span>
```

### Typing Animation
```html
<span data-typewriter="Hello World!" data-speed="100"></span>
```

### Parallax Scroll
```html
<div data-parallax="0.5">Parallax element</div>
```

### Scroll Progress Bar
```html
<div data-scroll-progress style="height: 4px; background: #6366f1;"></div>
```

### Navbar Scroll Effect
```html
<nav data-navbar-scroll>Navigation</nav>
```
"""


# Singleton instance
animation_library = AnimationLibrary()
