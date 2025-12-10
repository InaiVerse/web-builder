import os
import json
import asyncio
from typing import Optional, Dict, Any, List
import google.generativeai as genai
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path('.') / '.env'
load_dotenv(dotenv_path=env_path)

# Configure Gemini
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
GENAI_ENABLED = False

if api_key:
    genai.configure(api_key=api_key)
    GENAI_ENABLED = True
else:
    print("Warning: GOOGLE_API_KEY or GEMINI_API_KEY not found")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MULTI-PAGE WEBSITE PROMPT - Generates navigation structure + all pages
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

MULTI_PAGE_PROMPT = """You are Next Inai — an ELITE creative web designer creating STUNNING multi-page websites.

🎨 USER REQUEST: {prompt}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📄 CREATE A MULTI-PAGE WEBSITE WITH NAVIGATION

Generate {num_pages} pages: {page_list}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🚀 CREATIVE REQUIREMENTS FOR EACH PAGE:

1. **CONSISTENT NAVIGATION** - Same header/nav on all pages with active state
2. **UNIQUE PAGE LAYOUTS** - Each page has distinct design:
   - Home: Hero + Features + CTA
   - About: Story + Team + Values
   - Services/Products: Cards/Grid showcase
   - Contact: Form + Map + Info
   - Others: Custom creative layouts

3. **PREMIUM DESIGN ELEMENTS**:
   - Glassmorphism effects (backdrop-filter: blur)
   - Gradient backgrounds (animated)
   - Custom shadows, smooth transitions
   - Hover effects on all interactive elements

4. **MODERN ANIMATIONS**:
   - Fade-in on scroll (Intersection Observer)
   - Smooth page transitions via links
   - Floating/breathing CTAs
   - Staggered animations

5. **SHARED STYLES**:
   - Same color scheme across all pages
   - Consistent typography
   - Same footer on all pages

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚙️ TECHNICAL REQUIREMENTS:

1. **Tailwind CSS via CDN** - Primary styling
2. **Navigation links** - Use relative paths: href="about.html", href="contact.html"
3. **Active nav state** - Highlight current page in navigation
4. **Mobile hamburger menu** - Responsive navigation
5. **Shared JS** - Include scroll animations in each page

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ CRITICAL OUTPUT RULES:

1. Return ONLY valid JSON
2. Each page MUST be complete (<!DOCTYPE html> to </html>)
3. Minify HTML (minimal whitespace)
4. NO explanations, NO markdown
5. Keep each page under 15000 characters

**JSON FORMAT:**
{{
  "pages": [
    {{"id": "home", "filename": "index.html", "label": "Home", "body": "<!DOCTYPE html>..."}},
    {{"id": "about", "filename": "about.html", "label": "About", "body": "<!DOCTYPE html>..."}},
    ...
  ],
  "css": "/* shared custom CSS if needed */",
  "js": "/* shared JavaScript */"
}}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

NOW CREATE AN AMAZING {num_pages}-PAGE WEBSITE! 🚀✨
"""


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# SINGLE PAGE GENERATION PROMPT - For chunked generation
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

SINGLE_PAGE_PROMPT = """Create the {page_name} page for this website:

🎨 WEBSITE: {website_description}
📄 PAGE: {page_name} ({filename})
🎯 PURPOSE: {page_purpose}

NAVIGATION LINKS (include in header):
{nav_links}

DESIGN REQUIREMENTS:
- Color scheme: Use gradient from deep purple to vibrant pink
- Style: Modern, premium, glassmorphism effects
- Animations: Fade-in on scroll, hover effects
- Mobile: Responsive with hamburger menu

PAGE CONTENT ({page_name}):
{page_content_guide}

TECHNICAL:
- Tailwind CSS via CDN
- Complete HTML document
- Active state for current nav item
- Intersection Observer for animations

Return ONLY the HTML code (no JSON wrapper):
<!DOCTYPE html>
...
</html>
"""


MULTI_FILE_PROMPT_TEMPLATE = """You are Next Inai - expert full-stack developer.

User Request: {prompt}

Create a multi-file project. Return JSON with files array, mainEntry, description.
"""


class GeminiService:
    """Service for AI-powered website code generation using Gemini."""
    
    def __init__(self):
        self.enabled = GENAI_ENABLED
        self.model = None
        if GENAI_ENABLED:
            self.model = genai.GenerativeModel(
                model_name='models/gemini-2.0-flash',
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    top_p=0.95,
                    top_k=40,
                    max_output_tokens=131072,  # Maximum for Gemini 2.0 Flash
                    candidate_count=1
                )
            )
    
    async def generate_website(self, prompt: str, is_multi_file: bool, schema: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Generate website code using Gemini API."""
        if not self.enabled:
            raise Exception("Gemini API is not enabled.")
        
        # Detect if user wants multiple pages
        wants_multi_page = self._detect_multi_page_request(prompt)
        
        if wants_multi_page and not is_multi_file:
            print("🔄 Multi-page website detected - using chunked generation")
            return await self._generate_multi_page_website(prompt)
        elif is_multi_file:
            return await self._generate_multi_file_project(prompt)
        else:
            return await self._generate_single_page(prompt)
    
    def _detect_multi_page_request(self, prompt: str) -> bool:
        """Detect if user wants a multi-page website"""
        prompt_lower = prompt.lower()
        multi_page_triggers = [
            'multi page', 'multi-page', 'multiple pages',
            'pages:', 'with pages', 'navigation',
            'home, about', 'home page, about',
            'contact page', 'about page', 'services page',
            'different pages', 'several pages',
            '5 pages', '4 pages', '3 pages', 'few pages'
        ]
        return any(trigger in prompt_lower for trigger in multi_page_triggers)
    
    def _extract_pages_from_prompt(self, prompt: str) -> List[Dict[str, str]]:
        """Extract requested pages from prompt"""
        prompt_lower = prompt.lower()
        
        # Default pages
        default_pages = [
            {"id": "home", "filename": "index.html", "label": "Home"},
            {"id": "about", "filename": "about.html", "label": "About"},
            {"id": "services", "filename": "services.html", "label": "Services"},
            {"id": "contact", "filename": "contact.html", "label": "Contact"}
        ]
        
        # Check for specific page mentions
        pages = []
        
        page_mappings = {
            'home': {"id": "home", "filename": "index.html", "label": "Home"},
            'about': {"id": "about", "filename": "about.html", "label": "About"},
            'services': {"id": "services", "filename": "services.html", "label": "Services"},
            'products': {"id": "products", "filename": "products.html", "label": "Products"},
            'contact': {"id": "contact", "filename": "contact.html", "label": "Contact"},
            'portfolio': {"id": "portfolio", "filename": "portfolio.html", "label": "Portfolio"},
            'gallery': {"id": "gallery", "filename": "gallery.html", "label": "Gallery"},
            'blog': {"id": "blog", "filename": "blog.html", "label": "Blog"},
            'pricing': {"id": "pricing", "filename": "pricing.html", "label": "Pricing"},
            'team': {"id": "team", "filename": "team.html", "label": "Team"},
            'faq': {"id": "faq", "filename": "faq.html", "label": "FAQ"},
            'testimonials': {"id": "testimonials", "filename": "testimonials.html", "label": "Testimonials"},
            'menu': {"id": "menu", "filename": "menu.html", "label": "Menu"},
        }
        
        for page_key, page_info in page_mappings.items():
            if page_key in prompt_lower:
                if page_info not in pages:
                    pages.append(page_info)
        
        # Always include home if not explicitly mentioned
        if not any(p['id'] == 'home' for p in pages):
            pages.insert(0, page_mappings['home'])
        
        # If no pages detected, use defaults
        if len(pages) < 2:
            return default_pages
        
        return pages[:6]  # Max 6 pages to avoid truncation
    
    async def _generate_multi_page_website(self, prompt: str) -> Dict[str, Any]:
        """Generate multi-page website with proper navigation"""
        pages = self._extract_pages_from_prompt(prompt)
        page_list = ", ".join([p['label'] for p in pages])
        
        print(f"📄 Generating {len(pages)} pages: {page_list}")
        
        # Build the multi-page prompt
        full_prompt = MULTI_PAGE_PROMPT.format(
            prompt=prompt,
            num_pages=len(pages),
            page_list=page_list
        )
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                print(f"🚀 Attempt {attempt + 1}/{max_retries}")
                
                # Use JSON response mode
                model = genai.GenerativeModel(
                    model_name='models/gemini-2.0-flash',
                    generation_config=genai.GenerationConfig(
                        temperature=0.7,
                        max_output_tokens=131072,
                        response_mime_type="application/json"
                    )
                )
                
                result = await model.generate_content_async(full_prompt)
                response_text = result.text.strip()
                
                print(f"📊 Response length: {len(response_text)} chars")
                
                # Parse JSON
                try:
                    data = json.loads(response_text)
                    if "pages" in data and len(data["pages"]) > 0:
                        print(f"✅ Successfully generated {len(data['pages'])} pages")
                        return data
                except json.JSONDecodeError as e:
                    print(f"⚠️ JSON error: {e}")
                    
                    # Try to fix truncated JSON
                    fixed = self._try_fix_truncated_json(response_text, False)
                    if fixed:
                        print(f"✅ Fixed truncated JSON - {len(fixed['pages'])} pages")
                        return fixed
                    
                    if attempt < max_retries - 1:
                        # Reduce pages and retry
                        pages = pages[:3]
                        page_list = ", ".join([p['label'] for p in pages])
                        full_prompt = MULTI_PAGE_PROMPT.format(
                            prompt=prompt + " (KEEP EACH PAGE CONCISE - under 12000 chars)",
                            num_pages=len(pages),
                            page_list=page_list
                        )
                        continue
                    raise
                    
            except Exception as e:
                print(f"❌ Error: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(2)
                    continue
                raise
        
        raise Exception("Failed to generate multi-page website after all retries")
    
    async def _generate_single_page(self, prompt: str) -> Dict[str, Any]:
        """Generate a single comprehensive page"""
        single_prompt = f"""You are Next Inai - elite web designer.

Create a STUNNING single-page website for: {prompt}

REQUIREMENTS:
- Modern, premium design with glassmorphism
- Animations: scroll fade-in, hover effects, gradient animations
- Tailwind CSS via CDN
- Mobile responsive
- Sections: Hero, Features, About, CTA, Footer

Return ONLY valid JSON:
{{"pages": [{{"id": "home", "filename": "index.html", "label": "Home", "body": "<!DOCTYPE html>..."}}], "css": "", "js": ""}}
"""
        
        model = genai.GenerativeModel(
            model_name='models/gemini-2.0-flash',
            generation_config=genai.GenerationConfig(
                temperature=0.7,
                max_output_tokens=131072,
                response_mime_type="application/json"
            )
        )
        
        result = await model.generate_content_async(single_prompt)
        response_text = result.text.strip()
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            fixed = self._try_fix_truncated_json(response_text, False)
            if fixed:
                return fixed
            raise
    
    async def _generate_multi_file_project(self, prompt: str) -> Dict[str, Any]:
        """Generate multi-file project structure"""
        full_prompt = MULTI_FILE_PROMPT_TEMPLATE.format(prompt=prompt)
        
        model = genai.GenerativeModel(
            model_name='models/gemini-2.0-flash',
            generation_config=genai.GenerationConfig(
                temperature=0.7,
                max_output_tokens=131072,
                response_mime_type="application/json"
            )
        )
        
        result = await model.generate_content_async(full_prompt)
        return json.loads(result.text.strip())
    
    def _try_fix_truncated_json(self, response_text: str, is_multi_file: bool) -> Optional[Dict[str, Any]]:
        """Attempt to fix and parse truncated JSON responses."""
        try:
            fixed = response_text
            
            # Close unclosed strings
            if fixed.count('"') % 2 != 0:
                fixed += '"'
            
            # Count and close brackets
            open_braces = fixed.count('{') - fixed.count('}')
            open_brackets = fixed.count('[') - fixed.count(']')
            
            if open_brackets > 0:
                fixed += ']' * open_brackets
            if open_braces > 0:
                fixed += '}' * open_braces
            
            data = json.loads(fixed)
            
            # Validate structure
            if is_multi_file:
                if "files" in data and isinstance(data["files"], list):
                    return data
            else:
                if "pages" in data and isinstance(data["pages"], list):
                    if len(data["pages"]) > 0 and "body" in data["pages"][0]:
                        return data
            
            return None
            
        except Exception as e:
            print(f"Could not fix truncated JSON: {e}")
            return None


# Singleton instance
gemini_service = GeminiService()
