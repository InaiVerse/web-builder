"""
Element Locator - Intelligent element finding in HTML

Finds elements based on natural language descriptions:
- "the blue button"
- "header navigation"
- "product cards"
- "contact form"

Uses multiple strategies:
1. Text content matching
2. Class/ID matching
3. Semantic understanding
4. Visual context (color, position)
"""

from bs4 import BeautifulSoup
from typing import List, Dict, Optional, Tuple
import re


class ElementLocator:
    """Intelligently locate HTML elements from natural language descriptions"""
    
    def __init__(self):
        # Common element type keywords
        self.element_types = {
            'button': ['button', 'btn', 'cta', 'submit'],
            'heading': ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'title', 'heading'],
            'text': ['p', 'span', 'text', 'paragraph'],
            'link': ['a', 'link', 'anchor'],
            'image': ['img', 'image', 'picture', 'photo'],
            'card': ['card', 'box', 'item'],
            'section': ['section', 'container', 'block'],
            'form': ['form', 'input', 'field'],
            'nav': ['nav', 'navigation', 'menu'],
            'header': ['header', 'top', 'navbar'],
            'footer': ['footer', 'bottom'],
            'list': ['ul', 'ol', 'list'],
            'table': ['table', 'grid']
        }
        
        # Color keywords
        self.colors = {
            'red': ['red', '#f00', '#ff0000', 'rgb(255,0,0)', 'crimson', 'scarlet'],
            'blue': ['blue', '#00f', '#0000ff', 'rgb(0,0,255)', 'navy', 'azure'],
            'green': ['green', '#0f0', '#00ff00', 'rgb(0,255,0)', 'lime', 'emerald'],
            'yellow': ['yellow', '#ff0', '#ffff00', 'rgb(255,255,0)', 'gold'],
            'orange': ['orange', '#ffa500', 'rgb(255,165,0)'],
            'purple': ['purple', '#800080', 'violet', 'indigo'],
            'pink': ['pink', '#ffc0cb', 'rose'],
            'black': ['black', '#000', '#000000', 'rgb(0,0,0)'],
            'white': ['white', '#fff', '#ffffff', 'rgb(255,255,255)'],
            'gray': ['gray', 'grey', '#808080', 'silver']
        }
    
    def find_elements(
        self,
        html: str,
        description: str,
        context: Optional[str] = None
    ) -> List[Dict]:
        """
        Find elements matching natural language description
        
        Args:
            html: HTML content to search
            description: Natural language description (e.g., "blue button", "header logo")
            context: Additional context (e.g., "in hero section")
        
        Returns:
            List of matching elements with metadata
        """
        
        soup = BeautifulSoup(html, 'html.parser')
        description_lower = description.lower()
        
        # Strategy 1: Direct text match
        text_matches = self._find_by_text(soup, description)
        
        # Strategy 2: Element type + attributes
        type_matches = self._find_by_type_and_attributes(soup, description_lower)
        
        # Strategy 3: CSS selector inference
        selector_matches = self._find_by_inferred_selector(soup, description_lower)
        
        # Strategy 4: Semantic understanding
        semantic_matches = self._find_by_semantics(soup, description_lower, context)
        
        # Combine and rank results
        all_matches = []
        seen = set()
        
        for matches, score_boost in [
            (text_matches, 10),
            (type_matches, 5),
            (selector_matches, 3),
            (semantic_matches, 1)
        ]:
            for match in matches:
                element_id = id(match['element'])
                if element_id not in seen:
                    match['confidence'] += score_boost
                    all_matches.append(match)
                    seen.add(element_id)
        
        # Sort by confidence
        all_matches.sort(key=lambda x: x['confidence'], reverse=True)
        
        return all_matches[:10]  # Return top 10 matches
    
    def _find_by_text(self, soup: BeautifulSoup, description: str) -> List[Dict]:
        """Find elements by text content"""
        matches = []
        
        # Search for elements containing the text
        for element in soup.find_all(string=re.compile(re.escape(description), re.I)):
            parent = element.parent
            if parent:
                matches.append({
                    'element': parent,
                    'selector': self._generate_selector(parent),
                    'reason': f'Contains text: "{description}"',
                    'confidence': 20
                })
        
        return matches
    
    def _find_by_type_and_attributes(
        self,
        soup: BeautifulSoup,
        description: str
    ) -> List[Dict]:
        """Find elements by type and attributes (color, class, etc.)"""
        matches = []
        
        # Detect element type
        element_type = None
        for type_name, keywords in self.element_types.items():
            if any(keyword in description for keyword in keywords):
                element_type = type_name
                break
        
        # Detect color
        color = None
        for color_name, color_values in self.colors.items():
            if color_name in description:
                color = color_name
                break
        
        # Search based on type
        if element_type:
            # Get HTML tags for this type
            if element_type == 'button':
                elements = soup.find_all(['button', 'a', 'input'])
            elif element_type == 'heading':
                elements = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            elif element_type == 'link':
                elements = soup.find_all('a')
            elif element_type == 'image':
                elements = soup.find_all('img')
            elif element_type == 'card':
                elements = soup.find_all(class_=re.compile(r'card', re.I))
            else:
                elements = soup.find_all(element_type)
            
            for element in elements:
                confidence = 10
                reasons = [f'Type: {element_type}']
                
                # Check color
                if color:
                    style = element.get('style', '')
                    classes = ' '.join(element.get('class', []))
                    
                    color_found = False
                    for color_value in self.colors[color]:
                        if color_value in style.lower() or color_value in classes.lower():
                            color_found = True
                            break
                    
                    if color_found:
                        confidence += 15
                        reasons.append(f'Color: {color}')
                
                matches.append({
                    'element': element,
                    'selector': self._generate_selector(element),
                    'reason': ', '.join(reasons),
                    'confidence': confidence
                })
        
        return matches
    
    def _find_by_inferred_selector(
        self,
        soup: BeautifulSoup,
        description: str
    ) -> List[Dict]:
        """Infer CSS selector from description"""
        matches = []
        
        # Try to extract class names from description
        # e.g., "hero-button" → .hero-button
        words = description.split()
        for word in words:
            # Try as class
            elements = soup.find_all(class_=re.compile(re.escape(word), re.I))
            for element in elements:
                matches.append({
                    'element': element,
                    'selector': self._generate_selector(element),
                    'reason': f'Class contains: {word}',
                    'confidence': 8
                })
            
            # Try as ID
            elements = soup.find_all(id=re.compile(re.escape(word), re.I))
            for element in elements:
                matches.append({
                    'element': element,
                    'selector': self._generate_selector(element),
                    'reason': f'ID contains: {word}',
                    'confidence': 12
                })
        
        return matches
    
    def _find_by_semantics(
        self,
        soup: BeautifulSoup,
        description: str,
        context: Optional[str] = None
    ) -> List[Dict]:
        """Find elements using semantic understanding"""
        matches = []
        
        # Common semantic patterns
        patterns = {
            'logo': ['img', 'svg', 'a'],
            'menu': ['nav', 'ul'],
            'hero': ['section', 'div'],
            'cta': ['button', 'a'],
            'contact': ['form', 'section'],
            'about': ['section', 'div'],
            'pricing': ['section', 'div', 'table'],
            'testimonial': ['section', 'div', 'blockquote'],
            'gallery': ['section', 'div'],
            'feature': ['section', 'div']
        }
        
        for keyword, tags in patterns.items():
            if keyword in description:
                for tag in tags:
                    elements = soup.find_all(tag)
                    for element in elements:
                        # Check if element or its children contain keyword
                        text = element.get_text().lower()
                        classes = ' '.join(element.get('class', [])).lower()
                        element_id = element.get('id', '').lower()
                        
                        if keyword in text or keyword in classes or keyword in element_id:
                            matches.append({
                                'element': element,
                                'selector': self._generate_selector(element),
                                'reason': f'Semantic match: {keyword}',
                                'confidence': 12
                            })
        
        return matches
    
    def _generate_selector(self, element) -> str:
        """Generate CSS selector for element"""
        
        # Prefer ID
        if element.get('id'):
            return f"#{element['id']}"
        
        # Use class
        classes = element.get('class', [])
        if classes:
            return f"{element.name}.{'.'.join(classes[:2])}"  # Use first 2 classes
        
        # Use tag + nth-child
        parent = element.parent
        if parent:
            siblings = [s for s in parent.children if s.name == element.name]
            if len(siblings) > 1:
                index = siblings.index(element) + 1
                return f"{element.name}:nth-child({index})"
        
        return element.name
    
    def get_element_context(self, element) -> Dict:
        """Get context information about an element"""
        
        return {
            'tag': element.name,
            'id': element.get('id'),
            'classes': element.get('class', []),
            'text': element.get_text(strip=True)[:100],  # First 100 chars
            'attributes': dict(element.attrs),
            'parent': element.parent.name if element.parent else None,
            'children_count': len(list(element.children))
        }


# Singleton instance
element_locator = ElementLocator()
