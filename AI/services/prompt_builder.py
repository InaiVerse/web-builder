"""
Enhanced Prompt Builder for Builder.io-style website generation

This module creates comprehensive, context-rich prompts that leverage ALL metadata
to generate highly personalized, production-ready websites.

Key Features:
- Industry-specific templates
- Complete metadata integration
- No placeholder content
- Design system guidelines
- Animation requirements
- Accessibility standards
"""

from typing import Dict, List, Optional, Any
from datetime import datetime


class PromptBuilder:
    """
    Builder.io-style iterative prompt construction
    
    Transforms basic user prompts + metadata into comprehensive generation prompts
    that produce stunning, personalized websites.
    """
    
    
    def __init__(self):
        self.industry_detector = IndustryDetector()
        
        # Try to import industry templates
        try:
            from AI.templates.industry_templates import industry_templates
            self.templates = industry_templates
            self.use_templates = True
            print("✅ Industry templates loaded successfully")
        except ImportError as e:
            print(f"⚠️ Industry templates not available: {e}")
            self.templates = None
            self.use_templates = False
        
        # Try to import animation library
        try:
            from AI.services.animation_library import animation_library
            self.animations = animation_library
            self.use_animations = True
            print("✅ Animation library loaded successfully")
        except ImportError as e:
            print(f"⚠️ Animation library not available: {e}")
            self.animations = None
            self.use_animations = False
    
    def build_initial_generation_prompt(
        self,
        user_prompt: str,
        metadata: Dict,
        pages_required: Optional[List[str]] = None
    ) -> str:
        """
        Stage 1: Initial website generation with maximum context
        
        Args:
            user_prompt: Original user request
            metadata: Complete metadata from Q&A session
            pages_required: List of page names to generate
            
        Returns:
            Comprehensive prompt for Gemini
        """
        
        # Extract metadata components
        website_info = metadata.get('website_info', {})
        qa_data = website_info.get('questions_answers', {})
        features = metadata.get('features', [])
        theme = metadata.get('theme', {})
        
        # Detect industry
        business_type = website_info.get('business_type', '')
        industry = self.industry_detector.detect(user_prompt, business_type, qa_data)
        
        # Build comprehensive prompt
        prompt = f"""# 🎨 WEBSITE GENERATION REQUEST

## 📋 User's Original Request
{user_prompt}

## 🏢 Business Context (from Q&A Session)

### Core Information
- **Business Name**: {qa_data.get('business_name', 'N/A')}
- **Business Type**: {business_type or 'General'}
- **Industry**: {industry}
- **Target Audience**: {qa_data.get('target_audience', 'General public')}
- **Location**: {qa_data.get('location', 'N/A')}

### Value Proposition
- **Unique Selling Point**: {qa_data.get('usp', qa_data.get('unique_value', 'N/A'))}
- **Mission**: {qa_data.get('mission', 'N/A')}
- **Description**: {qa_data.get('business_description', qa_data.get('description', 'N/A'))}

### Contact Information
- **Email**: {qa_data.get('email', 'contact@example.com')}
- **Phone**: {qa_data.get('phone', qa_data.get('contact_number', 'N/A'))}
- **Address**: {qa_data.get('address', 'N/A')}
- **Social Media**: {self._format_social_media(qa_data)}

## 🎨 Design Preferences

### Color Scheme
- **Primary Color**: {theme.get('primary_color', '#6366f1')}
- **Secondary Color**: {theme.get('secondary_color', '#8b5cf6')}
- **Accent Color**: {theme.get('accent_color', '#ec4899')}
- **Background**: {theme.get('background_color', '#ffffff')}
- **Text Color**: {theme.get('text_color', '#1f2937')}

### Style & Tone
- **Design Style**: {website_info.get('style', 'Modern')}
- **Brand Tone**: {website_info.get('tone', 'Professional')}
- **Preferred Aesthetic**: {qa_data.get('design_preference', 'Clean and modern')}

## ✨ Required Features
{self._format_features(features)}

## 📄 Pages to Generate
{self._format_pages(pages_required or website_info.get('pages_required', ['Home', 'About', 'Contact']))}

## 🎯 Industry-Specific Requirements
{self._get_industry_requirements(industry, qa_data)}

---

# 🚀 GENERATION INSTRUCTIONS

## Design System Guidelines
{self._get_design_system_prompt()}

## Code Quality Standards
{self._get_code_standards_prompt()}

## Animation & Interactivity
{self._get_animation_requirements()}

## Accessibility Requirements (WCAG 2.1 AA)
{self._get_accessibility_requirements()}

## SEO Best Practices
{self._get_seo_requirements()}

---

# 📤 OUTPUT FORMAT

Generate a complete, production-ready website with:

1. **Semantic HTML5** - Proper structure with header, nav, main, sections, footer
2. **Tailwind CSS** - Via CDN for rapid styling
3. **Custom CSS** - For animations, effects, and unique styling
4. **Vanilla JavaScript** - For interactivity and animations
5. **Mobile-First** - Responsive design that works on all devices
6. **Personalized Content** - ALL content must use actual business data from above

Return ONLY valid JSON in this exact format:
```json
{{
  "pages": [
    {{
      "id": "home",
      "filename": "index.html",
      "label": "Home",
      "body": "<!DOCTYPE html>..."
    }}
  ],
  "css": "/* Custom CSS for animations and effects */",
  "js": "/* JavaScript for interactivity */"
}}
```

---

# ⚠️ CRITICAL REQUIREMENTS

## Content Rules (MUST FOLLOW):
1. ✅ Use "{qa_data.get('business_name', 'Your Business')}" - NOT "Company Name" or "Business Name"
2. ✅ Use actual business description - NOT "Lorem ipsum" or generic text
3. ✅ Use real contact info from above - NOT placeholder emails/phones
4. ✅ Use actual services/products from features - NOT generic examples
5. ✅ Use specified colors from theme - NOT random colors
6. ✅ Create relevant, specific content for {business_type} - NOT generic website content

## Design Rules:
1. ✅ Modern, premium design with glassmorphism effects
2. ✅ Smooth animations on scroll (Intersection Observer)
3. ✅ Hover effects on all interactive elements
4. ✅ Gradient backgrounds and overlays
5. ✅ Professional typography with proper hierarchy
6. ✅ Consistent spacing and alignment

## Technical Rules:
1. ✅ Valid, minified HTML
2. ✅ Mobile-responsive (breakpoints: 640px, 768px, 1024px, 1280px)
3. ✅ Fast loading (optimized images, lazy loading)
4. ✅ Cross-browser compatible
5. ✅ Accessible (WCAG 2.1 AA)
6. ✅ SEO-optimized (meta tags, semantic HTML, proper headings)

---

# 🎨 NOW CREATE AN AMAZING WEBSITE! 🚀

Remember: This is for a REAL business ({qa_data.get('business_name', 'client')}), not a demo.
Make it professional, polished, and production-ready!
"""
        
        return prompt
    
    def _format_social_media(self, qa_data: Dict) -> str:
        """Format social media links"""
        social = []
        
        if qa_data.get('facebook'):
            social.append(f"Facebook: {qa_data['facebook']}")
        if qa_data.get('instagram'):
            social.append(f"Instagram: {qa_data['instagram']}")
        if qa_data.get('twitter'):
            social.append(f"Twitter: {qa_data['twitter']}")
        if qa_data.get('linkedin'):
            social.append(f"LinkedIn: {qa_data['linkedin']}")
        
        return ', '.join(social) if social else 'N/A'
    
    def _format_features(self, features: List[Dict]) -> str:
        """Format features list with descriptions"""
        if not features:
            return "- Standard website features (navigation, contact form, responsive design)"
        
        formatted = []
        for feature in features:
            if feature.get('selected', True):
                label = feature.get('label', 'Feature')
                desc = feature.get('description', '')
                if desc:
                    formatted.append(f"- **{label}**: {desc}")
                else:
                    formatted.append(f"- {label}")
        
        return '\n'.join(formatted) if formatted else "- Standard website features"
    
    def _format_pages(self, pages: List[str]) -> str:
        """Format pages list with descriptions"""
        page_descriptions = {
            'Home': 'Hero section, key features, CTA, testimonials',
            'About': 'Company story, team, mission, values',
            'Services': 'Service offerings with descriptions and pricing',
            'Products': 'Product showcase with images and details',
            'Portfolio': 'Project gallery with case studies',
            'Contact': 'Contact form, location map, business hours',
            'Blog': 'Blog posts listing with featured articles',
            'FAQ': 'Frequently asked questions with answers',
            'Pricing': 'Pricing tiers with feature comparison',
            'Testimonials': 'Customer reviews and success stories'
        }
        
        formatted = []
        for page in pages:
            desc = page_descriptions.get(page, 'Standard page content')
            formatted.append(f"- **{page}**: {desc}")
        
        return '\n'.join(formatted)
    
    def _get_industry_requirements(self, industry: str, qa_data: Dict) -> str:
        """Get industry-specific requirements"""
        
        requirements = {
            "restaurant": f"""
### Restaurant-Specific Features

**Menu Section** (CRITICAL):
- Categorized menu items (Appetizers, Main Course, Desserts, Drinks)
- Each item: Name, Description, Price, Dietary icons (🌱 Vegan, 🌾 Gluten-free, 🌶️ Spicy)
- High-quality food photography
- Filterable by category and dietary preferences

**Reservation System**:
- Date picker (calendar widget)
- Time slot selection
- Party size selector (2-20 people)
- Special requests textarea
- Confirmation message

**Gallery**:
- Professional food photography grid
- Lightbox for full-size images
- Categories: Food, Interior, Events

**Location & Hours**:
- Embedded Google Maps
- Business hours table
- Click-to-call phone button
- Directions link

**Design Style**:
- Warm, appetizing color palette (oranges, reds, browns)
- Elegant serif fonts for headings
- Food-focused imagery
- Subtle animations on menu items
""",
            
            "portfolio": f"""
### Portfolio-Specific Features

**Hero Section**:
- Animated name reveal effect
- Professional tagline
- Scroll indicator
- Background: Gradient or subtle pattern

**About Section**:
- Professional photo
- Bio paragraph
- Skills visualization (progress bars or icons)
- Years of experience highlight
- Download resume button

**Projects Grid**:
- Filterable by category (Web, Mobile, Design, etc.)
- Project cards with:
  - Featured image
  - Project title
  - Brief description
  - Technologies used (badges)
  - View project button
- Hover effects (scale, shadow)

**Services**:
- Service cards with icons
- Pricing (if applicable)
- What's included list
- CTA button

**Design Style**:
- Bold, creative design
- Dark mode option
- Parallax scrolling
- Smooth page transitions
- Modern, tech-forward aesthetic
""",
            
            "ecommerce": f"""
### E-commerce-Specific Features

**Product Grid**:
- Product cards with:
  - Product image
  - Name and price
  - Star rating
  - Sale badge (if discounted)
  - Quick view button
  - Add to cart button
- Filters: Category, Price range, Rating, Brand
- Sorting: Price (low to high), Popularity, Newest

**Product Detail Page**:
- Image gallery with zoom
- Product name and price
- Star rating and review count
- Description and specifications
- Size/color selector
- Quantity selector
- Add to cart button
- Related products section

**Shopping Cart**:
- Cart items list
- Quantity controls
- Remove item button
- Subtotal calculation
- Proceed to checkout button

**Trust Elements**:
- Security badges
- Money-back guarantee
- Free shipping info
- Customer reviews
- Return policy

**Design Style**:
- Clean, trustworthy design
- Clear CTAs
- Product-focused imagery
- Conversion-optimized layout
""",
            
            "saas": f"""
### SaaS-Specific Features

**Hero Section**:
- Clear value proposition headline
- Subheadline explaining benefits
- Primary CTA (Start free trial)
- Secondary CTA (Watch demo)
- Product screenshot or demo video
- Social proof (logos of companies using it)

**Features Section**:
- Icon-based feature grid
- Each feature:
  - Icon
  - Title
  - Description
  - Learn more link
- Benefits-focused copy

**Pricing Table**:
- 3-4 pricing tiers
- Monthly/Annual toggle
- Feature comparison
- Highlighted recommended plan
- CTA buttons for each tier

**Social Proof**:
- Customer logos
- Testimonials with photos
- Case studies
- Statistics (users, companies, etc.)

**FAQ Section**:
- Accordion-style questions
- Common objections addressed
- Link to full documentation

**Design Style**:
- Modern, professional
- Tech-forward aesthetic
- Clean, minimal design
- Strong CTAs
- Trust-building elements
"""
        }
        
        return requirements.get(industry, "")
    
    def _get_design_system_prompt(self) -> str:
        """Design system guidelines"""
        return """
### Typography Scale
```css
/* Headings */
h1: font-size: clamp(2.5rem, 5vw, 4rem); font-weight: 700; line-height: 1.1;
h2: font-size: clamp(2rem, 4vw, 3rem); font-weight: 600; line-height: 1.2;
h3: font-size: clamp(1.5rem, 3vw, 2rem); font-weight: 600; line-height: 1.3;

/* Body */
body: font-size: 16px; line-height: 1.6; (mobile)
body: font-size: 18px; line-height: 1.7; (desktop)

/* Font Stack */
font-family: 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
```

### Spacing System (Tailwind)
- Use: 4, 8, 12, 16, 24, 32, 48, 64, 96px
- Classes: p-4, m-8, gap-6, space-y-4

### Color Usage
- **Primary**: Brand color (CTAs, links, accents)
- **Secondary**: Supporting color (highlights, badges)
- **Neutral**: Grays (text, borders, backgrounds)
- **Semantic**: Green (success), Red (error), Yellow (warning)

### Component Patterns
```css
/* Cards */
.card {
  @apply rounded-xl shadow-lg p-6 bg-white;
  @apply hover:shadow-2xl transition-shadow duration-300;
}

/* Buttons */
.btn-primary {
  @apply px-6 py-3 rounded-lg font-semibold;
  @apply bg-primary text-white;
  @apply hover:bg-primary-dark transform hover:scale-105;
  @apply transition-all duration-200;
}

/* Inputs */
.form-input {
  @apply w-full px-4 py-3 rounded-lg border-2 border-gray-300;
  @apply focus:border-primary focus:ring-4 focus:ring-primary/20;
  @apply transition-all duration-200;
}
```

### Layout Patterns
- **Container**: max-width: 1280px, padding: 0 1rem
- **Grid**: grid-cols-1 md:grid-cols-2 lg:grid-cols-3
- **Flex**: flex flex-col md:flex-row gap-6
"""
    
    def _get_code_standards_prompt(self) -> str:
        """Code quality standards"""
        return """
### HTML Standards
1. ✅ Use semantic HTML5 tags: `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>`
2. ✅ All images MUST have descriptive `alt` text
3. ✅ Forms MUST have associated `<label>` elements
4. ✅ Use proper heading hierarchy (only one `<h1>` per page)
5. ✅ Include ARIA attributes for accessibility
6. ✅ Valid HTML (no unclosed tags, proper nesting)

### CSS Standards
1. ✅ Mobile-first approach (use `min-width` media queries)
2. ✅ Use CSS custom properties for theming
3. ✅ Avoid `!important` (use specificity correctly)
4. ✅ Use CSS Grid and Flexbox for layouts
5. ✅ Group related styles together
6. ✅ Use meaningful class names (BEM methodology)

### JavaScript Standards
1. ✅ Use modern ES6+ syntax (const, let, arrow functions)
2. ✅ Event delegation for better performance
3. ✅ Debounce scroll/resize events
4. ✅ Progressive enhancement (works without JS)
5. ✅ No jQuery dependencies
6. ✅ Comment complex logic
"""
    
    def _get_animation_requirements(self) -> str:
        """Animation guidelines"""
        return """
### Required Animations

**1. Scroll Animations** (Intersection Observer):
```javascript
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -100px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('animate-in');
        }
    });
}, observerOptions);

document.querySelectorAll('.fade-in, .slide-up, .scale-in').forEach(el => {
    observer.observe(el);
});
```

**2. CSS Animation Classes**:
```css
/* Fade In */
.fade-in {
    opacity: 0;
    transition: opacity 0.6s ease-out;
}
.fade-in.animate-in {
    opacity: 1;
}

/* Slide Up */
.slide-up {
    opacity: 0;
    transform: translateY(30px);
    transition: all 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}
.slide-up.animate-in {
    opacity: 1;
    transform: translateY(0);
}

/* Scale In */
.scale-in {
    opacity: 0;
    transform: scale(0.9);
    transition: all 0.5s ease-out;
}
.scale-in.animate-in {
    opacity: 1;
    transform: scale(1);
}

/* Floating CTA */
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}
.floating {
    animation: float 3s ease-in-out infinite;
}

/* Gradient Animation */
@keyframes gradient {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.animated-gradient {
    background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
    background-size: 400% 400%;
    animation: gradient 15s ease infinite;
}
```

**3. Hover Effects**:
```css
/* Card Hover */
.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 20px 40px rgba(0,0,0,0.15);
}

/* Button Hover */
.btn:hover {
    transform: scale(1.05);
    box-shadow: 0 10px 20px rgba(0,0,0,0.2);
}

/* Image Hover */
.image-hover {
    overflow: hidden;
}
.image-hover img {
    transition: transform 0.3s ease;
}
.image-hover:hover img {
    transform: scale(1.1);
}
```

### Animation Principles
- **Duration**: 200-400ms for micro-interactions, 600-800ms for major animations
- **Easing**: `cubic-bezier(0.4, 0, 0.2, 1)` for smooth, natural feel
- **Respect**: `prefers-reduced-motion` media query
- **Performance**: Use GPU-accelerated properties (`transform`, `opacity`)
"""
    
    def _get_accessibility_requirements(self) -> str:
        """WCAG 2.1 AA requirements"""
        return """
### Accessibility Checklist (WCAG 2.1 AA)

**Color & Contrast**:
- [ ] Text contrast ratio ≥ 4.5:1 (normal text)
- [ ] Large text contrast ratio ≥ 3:1 (18pt+ or 14pt+ bold)
- [ ] Don't rely on color alone to convey information

**Keyboard Navigation**:
- [ ] All interactive elements keyboard accessible
- [ ] Logical tab order
- [ ] Visible focus indicators (outline or ring)
- [ ] Skip to main content link

**Images & Media**:
- [ ] All images have descriptive alt text
- [ ] Decorative images have empty alt (`alt=""`)
- [ ] Complex images have long descriptions

**Forms**:
- [ ] Labels associated with inputs (`<label for="id">`)
- [ ] Error messages clearly identified
- [ ] Required fields indicated
- [ ] Form validation with clear feedback

**Structure**:
- [ ] Proper heading hierarchy (h1 → h2 → h3)
- [ ] Semantic HTML elements
- [ ] ARIA landmarks (role="navigation", role="main")
- [ ] ARIA labels for icon buttons

**Implementation**:
```html
<!-- Good Example -->
<button aria-label="Close menu" class="icon-btn">
    <svg aria-hidden="true">...</svg>
</button>

<img src="team.jpg" alt="Our team of 5 developers at the office">

<label for="email">Email Address</label>
<input type="email" id="email" required aria-required="true">
```
"""
    
    def _get_seo_requirements(self) -> str:
        """SEO best practices"""
        return """
### SEO Optimization

**Meta Tags** (Required in every page):
```html
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{Business Name} - {Page Title}</title>
    <meta name="description" content="{Compelling 150-160 char description}">
    <meta name="keywords" content="{Relevant keywords}">
    
    <!-- Open Graph (Social Media) -->
    <meta property="og:title" content="{Page Title}">
    <meta property="og:description" content="{Description}">
    <meta property="og:image" content="{Image URL}">
    <meta property="og:url" content="{Page URL}">
    
    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{Page Title}">
    <meta name="twitter:description" content="{Description}">
</head>
```

**Semantic HTML**:
- Use `<header>`, `<nav>`, `<main>`, `<article>`, `<section>`, `<footer>`
- Proper heading hierarchy (only one `<h1>`)
- Descriptive link text (not "click here")

**Performance**:
- Lazy load images: `<img loading="lazy">`
- Minified HTML/CSS/JS
- Optimized images (WebP format)

**Structured Data** (JSON-LD):
```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "{Business Name}",
  "description": "{Description}",
  "url": "{Website URL}",
  "telephone": "{Phone}",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "{Street}",
    "addressLocality": "{City}",
    "addressRegion": "{State}",
    "postalCode": "{ZIP}"
  }
}
</script>
```
"""


class IndustryDetector:
    """Detect industry/business type from user input"""
    
    def detect(self, prompt: str, business_type: str, qa_data: Dict) -> str:
        """
        Detect industry from multiple sources
        
        Returns: restaurant, portfolio, ecommerce, saas, blog, or general
        """
        
        # Combine all text sources
        text = f"{prompt} {business_type} {qa_data.get('business_description', '')}".lower()
        
        # Industry keywords
        industries = {
            "restaurant": [
                'restaurant', 'cafe', 'food', 'menu', 'dining', 'bakery',
                'bar', 'bistro', 'eatery', 'cuisine', 'chef', 'reservation'
            ],
            "portfolio": [
                'portfolio', 'designer', 'developer', 'freelance', 'creative',
                'artist', 'photographer', 'writer', 'showcase', 'projects'
            ],
            "ecommerce": [
                'shop', 'store', 'ecommerce', 'e-commerce', 'product', 'cart',
                'buy', 'sell', 'retail', 'marketplace', 'checkout'
            ],
            "saas": [
                'saas', 'software', 'app', 'platform', 'dashboard', 'subscription',
                'service', 'tool', 'solution', 'cloud', 'api'
            ],
            "blog": [
                'blog', 'article', 'post', 'news', 'magazine', 'publication',
                'journal', 'content', 'writer', 'author'
            ]
        }
        
        # Count matches for each industry
        scores = {}
        for industry, keywords in industries.items():
            score = sum(1 for keyword in keywords if keyword in text)
            if score > 0:
                scores[industry] = score
        
        # Return industry with highest score
        if scores:
            return max(scores, key=scores.get)
        
        return "general"


# Singleton instance
prompt_builder = PromptBuilder()
