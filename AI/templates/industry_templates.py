"""
Industry Templates - Pre-built templates for different business types

Provides industry-specific sections, layouts, and components for:
- Restaurant/Cafe
- Portfolio/Designer
- E-commerce/Shop
- SaaS/Software
- Blog/Content
"""

from typing import Dict, List, Any


class IndustryTemplates:
    """Pre-built templates for different industries"""
    
    TEMPLATES = {
        "restaurant": {
            "name": "Restaurant/Cafe",
            "description": "Perfect for restaurants, cafes, bakeries, and food businesses",
            "sections": [
                "hero_with_reservation",
                "menu_showcase",
                "chef_story",
                "photo_gallery",
                "customer_reviews",
                "location_hours",
                "contact_form"
            ],
            "color_palette": {
                "primary": "#d97706",      # Warm orange
                "secondary": "#dc2626",    # Red
                "accent": "#78350f",       # Brown
                "neutral": "#f5f5f4",      # Light gray
                "text": "#1f2937"          # Dark gray
            },
            "fonts": {
                "heading": "'Playfair Display', serif",
                "body": "'Lato', sans-serif"
            },
            "components": {
                "hero": """
<!-- Restaurant Hero Section -->
<section class="hero-restaurant relative h-screen flex items-center justify-center text-white">
    <div class="absolute inset-0 bg-gradient-to-r from-orange-900/80 to-red-900/80"></div>
    <div class="absolute inset-0 bg-cover bg-center" style="background-image: url('https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1920');"></div>
    
    <div class="relative z-10 text-center px-4 max-w-4xl mx-auto">
        <h1 class="text-5xl md:text-7xl font-bold mb-6 animate-fade-in">{business_name}</h1>
        <p class="text-xl md:text-2xl mb-8 animate-slide-up">{tagline}</p>
        <div class="flex gap-4 justify-center animate-scale-in">
            <a href="#menu" class="btn-primary px-8 py-4 bg-orange-600 hover:bg-orange-700 rounded-lg font-semibold text-lg transition-all hover:scale-105">View Menu</a>
            <a href="#reservation" class="btn-secondary px-8 py-4 bg-white text-orange-600 hover:bg-gray-100 rounded-lg font-semibold text-lg transition-all hover:scale-105">Reserve Table</a>
        </div>
    </div>
</section>
""",
                "menu_section": """
<!-- Menu Section -->
<section id="menu" class="py-20 bg-gray-50">
    <div class="container mx-auto px-4">
        <h2 class="text-4xl md:text-5xl font-bold text-center mb-12">Our Menu</h2>
        
        <!-- Menu Categories -->
        <div class="flex flex-wrap justify-center gap-4 mb-12">
            <button class="menu-filter active px-6 py-3 rounded-full bg-orange-600 text-white font-semibold" data-category="all">All</button>
            <button class="menu-filter px-6 py-3 rounded-full bg-white text-gray-700 font-semibold hover:bg-orange-100" data-category="appetizers">Appetizers</button>
            <button class="menu-filter px-6 py-3 rounded-full bg-white text-gray-700 font-semibold hover:bg-orange-100" data-category="mains">Main Course</button>
            <button class="menu-filter px-6 py-3 rounded-full bg-white text-gray-700 font-semibold hover:bg-orange-100" data-category="desserts">Desserts</button>
            <button class="menu-filter px-6 py-3 rounded-full bg-white text-gray-700 font-semibold hover:bg-orange-100" data-category="drinks">Drinks</button>
        </div>
        
        <!-- Menu Items Grid -->
        <div class="grid md:grid-cols-2 gap-8 max-w-6xl mx-auto">
            <!-- Menu Item -->
            <div class="menu-item bg-white p-6 rounded-xl shadow-lg hover:shadow-2xl transition-all" data-category="appetizers">
                <div class="flex justify-between items-start mb-3">
                    <div>
                        <h3 class="text-xl font-bold text-gray-800">Bruschetta</h3>
                        <div class="flex gap-2 mt-2">
                            <span class="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">🌱 Vegan</span>
                        </div>
                    </div>
                    <span class="text-2xl font-bold text-orange-600">$8</span>
                </div>
                <p class="text-gray-600">Toasted bread topped with fresh tomatoes, garlic, basil, and olive oil</p>
            </div>
            
            <!-- Add more menu items dynamically -->
        </div>
    </div>
</section>
""",
                "reservation_form": """
<!-- Reservation Section -->
<section id="reservation" class="py-20 bg-gradient-to-br from-orange-50 to-red-50">
    <div class="container mx-auto px-4 max-w-2xl">
        <h2 class="text-4xl md:text-5xl font-bold text-center mb-12">Reserve Your Table</h2>
        
        <form class="reservation-form bg-white p-8 rounded-2xl shadow-2xl">
            <div class="grid md:grid-cols-2 gap-6 mb-6">
                <div>
                    <label class="block text-gray-700 font-semibold mb-2">Name</label>
                    <input type="text" class="w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-orange-500 focus:ring-4 focus:ring-orange-100 transition-all" required>
                </div>
                <div>
                    <label class="block text-gray-700 font-semibold mb-2">Email</label>
                    <input type="email" class="w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-orange-500 focus:ring-4 focus:ring-orange-100 transition-all" required>
                </div>
            </div>
            
            <div class="grid md:grid-cols-2 gap-6 mb-6">
                <div>
                    <label class="block text-gray-700 font-semibold mb-2">Date</label>
                    <input type="date" class="w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-orange-500 focus:ring-4 focus:ring-orange-100 transition-all" required>
                </div>
                <div>
                    <label class="block text-gray-700 font-semibold mb-2">Time</label>
                    <input type="time" class="w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-orange-500 focus:ring-4 focus:ring-orange-100 transition-all" required>
                </div>
            </div>
            
            <div class="mb-6">
                <label class="block text-gray-700 font-semibold mb-2">Party Size</label>
                <select class="w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-orange-500 focus:ring-4 focus:ring-orange-100 transition-all" required>
                    <option>2 People</option>
                    <option>4 People</option>
                    <option>6 People</option>
                    <option>8+ People</option>
                </select>
            </div>
            
            <div class="mb-6">
                <label class="block text-gray-700 font-semibold mb-2">Special Requests</label>
                <textarea class="w-full px-4 py-3 rounded-lg border-2 border-gray-300 focus:border-orange-500 focus:ring-4 focus:ring-orange-100 transition-all" rows="3"></textarea>
            </div>
            
            <button type="submit" class="w-full bg-orange-600 hover:bg-orange-700 text-white font-bold py-4 rounded-lg transition-all hover:scale-105 shadow-lg">
                Reserve Now
            </button>
        </form>
    </div>
</section>
"""
            },
            "javascript": """
// Restaurant Menu Filter
document.querySelectorAll('.menu-filter').forEach(button => {
    button.addEventListener('click', function() {
        // Update active button
        document.querySelectorAll('.menu-filter').forEach(btn => {
            btn.classList.remove('active', 'bg-orange-600', 'text-white');
            btn.classList.add('bg-white', 'text-gray-700');
        });
        this.classList.add('active', 'bg-orange-600', 'text-white');
        this.classList.remove('bg-white', 'text-gray-700');
        
        // Filter menu items
        const category = this.dataset.category;
        document.querySelectorAll('.menu-item').forEach(item => {
            if (category === 'all' || item.dataset.category === category) {
                item.style.display = 'block';
                item.classList.add('animate-fade-in');
            } else {
                item.style.display = 'none';
            }
        });
    });
});

// Reservation Form
document.querySelector('.reservation-form')?.addEventListener('submit', function(e) {
    e.preventDefault();
    alert('Reservation request submitted! We will confirm via email.');
    this.reset();
});
"""
        },
        
        "portfolio": {
            "name": "Portfolio/Designer",
            "description": "Perfect for designers, developers, photographers, and creatives",
            "sections": [
                "hero_animated",
                "about_with_skills",
                "project_grid",
                "services_pricing",
                "testimonials",
                "contact_form"
            ],
            "color_palette": {
                "primary": "#6366f1",      # Indigo
                "secondary": "#8b5cf6",    # Purple
                "accent": "#ec4899",       # Pink
                "neutral": "#0f172a",      # Dark
                "text": "#f1f5f9"          # Light
            },
            "fonts": {
                "heading": "'Poppins', sans-serif",
                "body": "'Inter', sans-serif"
            },
            "components": {
                "hero": """
<!-- Portfolio Hero Section -->
<section class="hero-portfolio min-h-screen flex items-center justify-center bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 text-white relative overflow-hidden">
    <!-- Animated Background -->
    <div class="absolute inset-0 opacity-20">
        <div class="absolute top-0 left-0 w-96 h-96 bg-purple-500 rounded-full blur-3xl animate-pulse"></div>
        <div class="absolute bottom-0 right-0 w-96 h-96 bg-pink-500 rounded-full blur-3xl animate-pulse" style="animation-delay: 1s;"></div>
    </div>
    
    <div class="relative z-10 text-center px-4 max-w-4xl mx-auto">
        <div class="mb-8 animate-fade-in">
            <span class="text-pink-400 font-semibold text-lg">👋 Hello, I'm</span>
        </div>
        <h1 class="text-6xl md:text-8xl font-bold mb-6 animate-slide-up bg-clip-text text-transparent bg-gradient-to-r from-purple-400 to-pink-400">
            {business_name}
        </h1>
        <p class="text-2xl md:text-3xl mb-8 text-gray-300 animate-slide-up" style="animation-delay: 0.2s;">
            {tagline}
        </p>
        <div class="flex gap-4 justify-center animate-scale-in" style="animation-delay: 0.4s;">
            <a href="#projects" class="btn-primary px-8 py-4 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 rounded-lg font-semibold text-lg transition-all hover:scale-105 shadow-2xl">
                View My Work
            </a>
            <a href="#contact" class="btn-secondary px-8 py-4 bg-white/10 backdrop-blur-lg hover:bg-white/20 rounded-lg font-semibold text-lg transition-all hover:scale-105">
                Get in Touch
            </a>
        </div>
    </div>
    
    <!-- Scroll Indicator -->
    <div class="absolute bottom-8 left-1/2 transform -translate-x-1/2 animate-bounce">
        <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 14l-7 7m0 0l-7-7m7 7V3"></path>
        </svg>
    </div>
</section>
""",
                "projects_grid": """
<!-- Projects Section -->
<section id="projects" class="py-20 bg-gray-900 text-white">
    <div class="container mx-auto px-4">
        <h2 class="text-4xl md:text-5xl font-bold text-center mb-4">Featured Projects</h2>
        <p class="text-gray-400 text-center mb-12 max-w-2xl mx-auto">
            A selection of my recent work across web design, branding, and digital experiences
        </p>
        
        <!-- Filter Buttons -->
        <div class="flex flex-wrap justify-center gap-4 mb-12">
            <button class="project-filter active px-6 py-3 rounded-full bg-gradient-to-r from-purple-600 to-pink-600 text-white font-semibold" data-category="all">All</button>
            <button class="project-filter px-6 py-3 rounded-full bg-gray-800 text-gray-300 font-semibold hover:bg-gray-700" data-category="web">Web Design</button>
            <button class="project-filter px-6 py-3 rounded-full bg-gray-800 text-gray-300 font-semibold hover:bg-gray-700" data-category="mobile">Mobile Apps</button>
            <button class="project-filter px-6 py-3 rounded-full bg-gray-800 text-gray-300 font-semibold hover:bg-gray-700" data-category="branding">Branding</button>
        </div>
        
        <!-- Projects Grid -->
        <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            <!-- Project Card -->
            <div class="project-card group relative overflow-hidden rounded-2xl bg-gray-800 hover:scale-105 transition-all duration-300" data-category="web">
                <div class="aspect-video bg-gradient-to-br from-purple-500 to-pink-500 relative overflow-hidden">
                    <img src="https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=600" alt="Project" class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500">
                    <div class="absolute inset-0 bg-gradient-to-t from-gray-900 via-gray-900/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                </div>
                <div class="p-6">
                    <div class="flex gap-2 mb-3">
                        <span class="text-xs bg-purple-600 px-3 py-1 rounded-full">Web Design</span>
                        <span class="text-xs bg-pink-600 px-3 py-1 rounded-full">UI/UX</span>
                    </div>
                    <h3 class="text-xl font-bold mb-2">E-commerce Platform</h3>
                    <p class="text-gray-400 mb-4">Modern e-commerce solution with seamless checkout experience</p>
                    <a href="#" class="text-purple-400 hover:text-purple-300 font-semibold flex items-center gap-2">
                        View Case Study
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path>
                        </svg>
                    </a>
                </div>
            </div>
            
            <!-- Add more project cards dynamically -->
        </div>
    </div>
</section>
""",
                "skills_section": """
<!-- Skills Section -->
<section class="py-20 bg-gray-800 text-white">
    <div class="container mx-auto px-4 max-w-4xl">
        <h2 class="text-4xl font-bold text-center mb-12">Skills & Expertise</h2>
        
        <div class="grid md:grid-cols-2 gap-8">
            <!-- Skill -->
            <div class="skill-item">
                <div class="flex justify-between mb-2">
                    <span class="font-semibold">UI/UX Design</span>
                    <span class="text-purple-400">95%</span>
                </div>
                <div class="h-3 bg-gray-700 rounded-full overflow-hidden">
                    <div class="h-full bg-gradient-to-r from-purple-600 to-pink-600 rounded-full animate-skill-bar" style="width: 95%;"></div>
                </div>
            </div>
            
            <div class="skill-item">
                <div class="flex justify-between mb-2">
                    <span class="font-semibold">Frontend Development</span>
                    <span class="text-purple-400">90%</span>
                </div>
                <div class="h-3 bg-gray-700 rounded-full overflow-hidden">
                    <div class="h-full bg-gradient-to-r from-purple-600 to-pink-600 rounded-full animate-skill-bar" style="width: 90%; animation-delay: 0.2s;"></div>
                </div>
            </div>
            
            <!-- Add more skills -->
        </div>
    </div>
</section>
"""
            },
            "javascript": """
// Portfolio Project Filter
document.querySelectorAll('.project-filter').forEach(button => {
    button.addEventListener('click', function() {
        // Update active button
        document.querySelectorAll('.project-filter').forEach(btn => {
            btn.classList.remove('active', 'bg-gradient-to-r', 'from-purple-600', 'to-pink-600');
            btn.classList.add('bg-gray-800', 'text-gray-300');
        });
        this.classList.add('active', 'bg-gradient-to-r', 'from-purple-600', 'to-pink-600');
        this.classList.remove('bg-gray-800', 'text-gray-300');
        
        // Filter projects
        const category = this.dataset.category;
        document.querySelectorAll('.project-card').forEach(card => {
            if (category === 'all' || card.dataset.category === category) {
                card.style.display = 'block';
                card.classList.add('animate-fade-in');
            } else {
                card.style.display = 'none';
            }
        });
    });
});

// Skill Bar Animation
const observerOptions = {
    threshold: 0.5
};

const skillObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.querySelector('.animate-skill-bar').style.width = entry.target.querySelector('.animate-skill-bar').style.width;
        }
    });
}, observerOptions);

document.querySelectorAll('.skill-item').forEach(skill => {
    skillObserver.observe(skill);
});
"""
        },
        
        "ecommerce": {
            "name": "E-commerce/Shop",
            "description": "Perfect for online stores, product catalogs, and marketplaces",
            "sections": [
                "hero_products",
                "featured_products",
                "categories",
                "product_grid",
                "testimonials",
                "newsletter"
            ],
            "color_palette": {
                "primary": "#10b981",      # Green
                "secondary": "#3b82f6",    # Blue
                "accent": "#f59e0b",       # Amber
                "neutral": "#f9fafb",      # Light
                "text": "#111827"          # Dark
            },
            "fonts": {
                "heading": "'Montserrat', sans-serif",
                "body": "'Open Sans', sans-serif"
            },
            "components": {
                "hero": """
<!-- E-commerce Hero -->
<section class="hero-ecommerce bg-gradient-to-r from-green-50 to-blue-50 py-20">
    <div class="container mx-auto px-4">
        <div class="grid md:grid-cols-2 gap-12 items-center">
            <div class="animate-slide-left">
                <span class="text-green-600 font-semibold mb-4 block">NEW COLLECTION</span>
                <h1 class="text-5xl md:text-6xl font-bold mb-6 text-gray-900">
                    {business_name}
                </h1>
                <p class="text-xl text-gray-600 mb-8">
                    {tagline}
                </p>
                <div class="flex gap-4">
                    <a href="#products" class="btn-primary px-8 py-4 bg-green-600 hover:bg-green-700 text-white rounded-lg font-semibold transition-all hover:scale-105 shadow-lg">
                        Shop Now
                    </a>
                    <a href="#categories" class="btn-secondary px-8 py-4 bg-white hover:bg-gray-100 text-gray-900 rounded-lg font-semibold transition-all hover:scale-105 shadow-lg">
                        Browse Categories
                    </a>
                </div>
                
                <!-- Trust Badges -->
                <div class="flex gap-6 mt-8 text-sm text-gray-600">
                    <div class="flex items-center gap-2">
                        <svg class="w-5 h-5 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                            <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"></path>
                            <path fill-rule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clip-rule="evenodd"></path>
                        </svg>
                        Free Shipping
                    </div>
                    <div class="flex items-center gap-2">
                        <svg class="w-5 h-5 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                            <path fill-rule="evenodd" d="M6.267 3.455a3.066 3.066 0 001.745-.723 3.066 3.066 0 013.976 0 3.066 3.066 0 001.745.723 3.066 3.066 0 012.812 2.812c.051.643.304 1.254.723 1.745a3.066 3.066 0 010 3.976 3.066 3.066 0 00-.723 1.745 3.066 3.066 0 01-2.812 2.812 3.066 3.066 0 00-1.745.723 3.066 3.066 0 01-3.976 0 3.066 3.066 0 00-1.745-.723 3.066 3.066 0 01-2.812-2.812 3.066 3.066 0 00-.723-1.745 3.066 3.066 0 010-3.976 3.066 3.066 0 00.723-1.745 3.066 3.066 0 012.812-2.812zm7.44 5.252a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path>
                        </svg>
                        Secure Payment
                    </div>
                    <div class="flex items-center gap-2">
                        <svg class="w-5 h-5 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path>
                        </svg>
                        30-Day Returns
                    </div>
                </div>
            </div>
            
            <div class="animate-slide-right">
                <img src="https://images.unsplash.com/photo-1441986300917-64674bd600d8?w=800" alt="Products" class="rounded-2xl shadow-2xl">
            </div>
        </div>
    </div>
</section>
""",
                "product_card": """
<!-- Product Card -->
<div class="product-card group bg-white rounded-xl shadow-lg overflow-hidden hover:shadow-2xl transition-all duration-300">
    <div class="relative overflow-hidden">
        <img src="https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400" alt="Product" class="w-full h-64 object-cover group-hover:scale-110 transition-transform duration-500">
        
        <!-- Sale Badge -->
        <div class="absolute top-4 right-4 bg-red-500 text-white px-3 py-1 rounded-full text-sm font-bold">
            -20%
        </div>
        
        <!-- Quick View -->
        <div class="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex items-center justify-center">
            <button class="bg-white text-gray-900 px-6 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-all">
                Quick View
            </button>
        </div>
    </div>
    
    <div class="p-6">
        <div class="flex items-center gap-2 mb-2">
            <div class="flex text-yellow-400">
                ★★★★★
            </div>
            <span class="text-sm text-gray-500">(48 reviews)</span>
        </div>
        
        <h3 class="text-lg font-bold text-gray-900 mb-2">Premium Wireless Headphones</h3>
        
        <div class="flex items-center gap-3 mb-4">
            <span class="text-2xl font-bold text-green-600">$79.99</span>
            <span class="text-lg text-gray-400 line-through">$99.99</span>
        </div>
        
        <button class="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-3 rounded-lg transition-all hover:scale-105 flex items-center justify-center gap-2">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"></path>
            </svg>
            Add to Cart
        </button>
    </div>
</div>
"""
            },
            "javascript": """
// E-commerce Add to Cart
document.querySelectorAll('.product-card button').forEach(button => {
    button.addEventListener('click', function(e) {
        e.preventDefault();
        
        // Add animation
        this.innerHTML = '<svg class="w-5 h-5 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg> Adding...';
        
        setTimeout(() => {
            this.innerHTML = '✓ Added to Cart';
            this.classList.add('bg-gray-800');
            
            setTimeout(() => {
                this.innerHTML = '<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"></path></svg> Add to Cart';
                this.classList.remove('bg-gray-800');
            }, 2000);
        }, 1000);
    });
});
"""
        }
    }
    
    def get_template(self, industry: str) -> Dict[str, Any]:
        """Get template for specific industry"""
        return self.TEMPLATES.get(industry, self.TEMPLATES["portfolio"])
    
    def get_all_industries(self) -> List[str]:
        """Get list of all available industries"""
        return list(self.TEMPLATES.keys())
    
    def get_component(self, industry: str, component_name: str) -> str:
        """Get specific component from industry template"""
        template = self.get_template(industry)
        return template.get("components", {}).get(component_name, "")
    
    def inject_template_into_prompt(self, base_prompt: str, industry: str, metadata: Dict) -> str:
        """Inject template-specific context into generation prompt"""
        
        template = self.get_template(industry)
        
        enhanced_prompt = f"""
{base_prompt}

## 🎨 INDUSTRY TEMPLATE: {template['name']}
{template['description']}

### Required Sections:
{', '.join(template['sections'])}

### Color Palette:
- Primary: {template['color_palette']['primary']}
- Secondary: {template['color_palette']['secondary']}
- Accent: {template['color_palette']['accent']}
- Neutral: {template['color_palette']['neutral']}

### Typography:
- Headings: {template['fonts']['heading']}
- Body: {template['fonts']['body']}

### Component Examples:
Use these as inspiration for structure and styling:

{self._format_components(template.get('components', {}))}

### JavaScript Functionality:
{template.get('javascript', '')}

---

**IMPORTANT**: Follow this template structure but personalize with actual business data from metadata!
"""
        return enhanced_prompt
    
    def _format_components(self, components: Dict[str, str]) -> str:
        """Format components for prompt"""
        formatted = []
        for name, code in components.items():
            formatted.append(f"**{name.replace('_', ' ').title()}**:\n{code[:500]}...\n")
        return "\n".join(formatted)


# Singleton instance
industry_templates = IndustryTemplates()
