"""
Quality Validator - Automated quality checks for generated websites

Validates:
- HTML structure and semantics
- Accessibility (WCAG 2.1 AA)
- SEO optimization
- Performance best practices
- Code quality
- Placeholder content detection
"""

from typing import Dict, List, Tuple
from bs4 import BeautifulSoup
import re


class QualityValidator:
    """Comprehensive quality validation for websites"""
    
    def __init__(self):
        self.min_passing_score = 70  # Minimum score to pass
    
    def validate_website(
        self,
        html: str,
        css: str = "",
        js: str = "",
        metadata: Dict = None
    ) -> Dict:
        """
        Run comprehensive quality checks
        
        Returns:
            Dict with overall_score, checks, issues, suggestions
        """
        
        results = {
            "overall_score": 0,
            "grade": "",
            "checks": {
                "structure": self._check_html_structure(html),
                "accessibility": self._check_accessibility(html),
                "seo": self._check_seo(html, metadata),
                "performance": self._check_performance(html, css, js),
                "content": self._check_content_quality(html, metadata),
                "design": self._check_design_quality(html, css)
            },
            "issues": [],
            "suggestions": [],
            "passed": False
        }
        
        # Calculate overall score (weighted average)
        weights = {
            "structure": 0.20,
            "accessibility": 0.25,
            "seo": 0.20,
            "performance": 0.15,
            "content": 0.15,
            "design": 0.05
        }
        
        total_score = 0
        for check_name, weight in weights.items():
            check_score = results["checks"][check_name]["score"]
            total_score += check_score * weight
        
        results["overall_score"] = round(total_score, 1)
        
        # Determine grade
        if results["overall_score"] >= 90:
            results["grade"] = "A+"
        elif results["overall_score"] >= 80:
            results["grade"] = "A"
        elif results["overall_score"] >= 70:
            results["grade"] = "B"
        elif results["overall_score"] >= 60:
            results["grade"] = "C"
        else:
            results["grade"] = "F"
        
        # Check if passed
        results["passed"] = results["overall_score"] >= self.min_passing_score
        
        # Collect all issues and suggestions
        for check_name, check_result in results["checks"].items():
            results["issues"].extend(check_result.get("issues", []))
            results["suggestions"].extend(check_result.get("suggestions", []))
        
        return results
    
    def _check_html_structure(self, html: str) -> Dict:
        """Check HTML structure quality"""
        soup = BeautifulSoup(html, 'html.parser')
        
        score = 100
        issues = []
        suggestions = []
        
        # Check DOCTYPE
        if not html.strip().startswith('<!DOCTYPE html>'):
            score -= 10
            issues.append("Missing DOCTYPE declaration")
            suggestions.append("Add <!DOCTYPE html> at the beginning")
        
        # Check for html, head, body tags
        if not soup.find('html'):
            score -= 15
            issues.append("Missing <html> tag")
        
        if not soup.find('head'):
            score -= 15
            issues.append("Missing <head> tag")
        
        if not soup.find('body'):
            score -= 15
            issues.append("Missing <body> tag")
        
        # Check semantic tags
        semantic_tags = ['header', 'nav', 'main', 'footer', 'article', 'section']
        found_tags = [tag for tag in semantic_tags if soup.find(tag)]
        
        if len(found_tags) < 3:
            score -= 10
            issues.append(f"Only {len(found_tags)} semantic tags used (header, nav, main, footer, etc.)")
            suggestions.append("Use more semantic HTML5 tags for better structure")
        
        # Check heading hierarchy
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        h1_count = len(soup.find_all('h1'))
        
        if h1_count == 0:
            score -= 10
            issues.append("No H1 heading found")
            suggestions.append("Add an H1 heading for the main page title")
        elif h1_count > 1:
            score -= 5
            issues.append(f"Multiple H1 tags found ({h1_count})")
            suggestions.append("Use only one H1 per page")
        
        # Check for proper nesting
        # (Basic check - could be more sophisticated)
        if '<div><div><div><div><div>' in html:
            score -= 5
            issues.append("Excessive div nesting detected")
            suggestions.append("Reduce div nesting for better maintainability")
        
        return {
            "score": max(score, 0),
            "issues": issues,
            "suggestions": suggestions,
            "details": {
                "semantic_tags_found": len(found_tags),
                "h1_count": h1_count,
                "total_headings": len(headings)
            }
        }
    
    def _check_accessibility(self, html: str) -> Dict:
        """Check WCAG 2.1 AA compliance"""
        soup = BeautifulSoup(html, 'html.parser')
        
        score = 100
        issues = []
        suggestions = []
        
        # Check images have alt text
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        
        if images_without_alt:
            penalty = min(len(images_without_alt) * 5, 20)
            score -= penalty
            issues.append(f"{len(images_without_alt)} images missing alt text")
            suggestions.append("Add descriptive alt text to all images")
        
        # Check form labels
        inputs = soup.find_all('input')
        inputs_without_labels = []
        
        for inp in inputs:
            input_type = inp.get('type', 'text')
            if input_type not in ['hidden', 'submit', 'button']:
                input_id = inp.get('id')
                if not input_id:
                    inputs_without_labels.append(inp)
                else:
                    label = soup.find('label', {'for': input_id})
                    if not label:
                        inputs_without_labels.append(inp)
        
        if inputs_without_labels:
            penalty = min(len(inputs_without_labels) * 5, 15)
            score -= penalty
            issues.append(f"{len(inputs_without_labels)} form inputs missing labels")
            suggestions.append("Associate labels with all form inputs using 'for' attribute")
        
        # Check for ARIA attributes on icon buttons
        buttons = soup.find_all('button')
        icon_buttons_without_aria = []
        
        for btn in buttons:
            # Check if button has only icon (no text)
            text_content = btn.get_text(strip=True)
            has_svg = btn.find('svg') is not None
            has_icon = 'icon' in str(btn.get('class', []))
            
            if (has_svg or has_icon) and not text_content:
                if not btn.get('aria-label'):
                    icon_buttons_without_aria.append(btn)
        
        if icon_buttons_without_aria:
            penalty = min(len(icon_buttons_without_aria) * 3, 10)
            score -= penalty
            issues.append(f"{len(icon_buttons_without_aria)} icon buttons missing aria-label")
            suggestions.append("Add aria-label to icon-only buttons")
        
        # Check for skip to main content link
        skip_link = soup.find('a', href='#main') or soup.find('a', href='#content')
        if not skip_link:
            score -= 5
            issues.append("Missing 'skip to main content' link")
            suggestions.append("Add skip navigation link for keyboard users")
        
        # Check for lang attribute on html tag
        html_tag = soup.find('html')
        if html_tag and not html_tag.get('lang'):
            score -= 5
            issues.append("Missing lang attribute on <html> tag")
            suggestions.append("Add lang='en' (or appropriate language) to <html> tag")
        
        return {
            "score": max(score, 0),
            "issues": issues,
            "suggestions": suggestions,
            "details": {
                "total_images": len(images),
                "images_without_alt": len(images_without_alt),
                "inputs_without_labels": len(inputs_without_labels),
                "icon_buttons_without_aria": len(icon_buttons_without_aria)
            }
        }
    
    def _check_seo(self, html: str, metadata: Dict = None) -> Dict:
        """Check SEO optimization"""
        soup = BeautifulSoup(html, 'html.parser')
        
        score = 100
        issues = []
        suggestions = []
        
        # Check title tag
        title = soup.find('title')
        if not title:
            score -= 20
            issues.append("Missing <title> tag")
            suggestions.append("Add a descriptive title tag")
        elif len(title.get_text()) < 30:
            score -= 10
            issues.append("Title tag too short (< 30 characters)")
            suggestions.append("Use a descriptive title of 50-60 characters")
        elif len(title.get_text()) > 60:
            score -= 5
            issues.append("Title tag too long (> 60 characters)")
            suggestions.append("Keep title under 60 characters")
        
        # Check meta description
        meta_desc = soup.find('meta', {'name': 'description'})
        if not meta_desc:
            score -= 15
            issues.append("Missing meta description")
            suggestions.append("Add meta description (150-160 characters)")
        elif meta_desc.get('content'):
            desc_length = len(meta_desc.get('content'))
            if desc_length < 120:
                score -= 10
                issues.append("Meta description too short (< 120 characters)")
                suggestions.append("Use 150-160 characters for meta description")
            elif desc_length > 160:
                score -= 5
                issues.append("Meta description too long (> 160 characters)")
        
        # Check meta viewport
        meta_viewport = soup.find('meta', {'name': 'viewport'})
        if not meta_viewport:
            score -= 10
            issues.append("Missing viewport meta tag")
            suggestions.append("Add <meta name='viewport' content='width=device-width, initial-scale=1.0'>")
        
        # Check H1 tag
        h1_tags = soup.find_all('h1')
        if len(h1_tags) == 0:
            score -= 15
            issues.append("No H1 tag found")
            suggestions.append("Add an H1 tag with main page title")
        elif len(h1_tags) > 1:
            score -= 5
            issues.append(f"Multiple H1 tags ({len(h1_tags)})")
            suggestions.append("Use only one H1 per page")
        
        # Check for Open Graph tags
        og_tags = soup.find_all('meta', property=re.compile(r'^og:'))
        if len(og_tags) < 3:
            score -= 10
            issues.append("Missing Open Graph tags")
            suggestions.append("Add og:title, og:description, og:image for social sharing")
        
        # Check for structured data (JSON-LD)
        json_ld = soup.find('script', type='application/ld+json')
        if not json_ld:
            score -= 10
            issues.append("Missing structured data (JSON-LD)")
            suggestions.append("Add schema.org structured data for better SEO")
        
        # Check image alt attributes (SEO perspective)
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        if images_without_alt:
            score -= 5
            issues.append(f"{len(images_without_alt)} images without alt text (affects SEO)")
        
        return {
            "score": max(score, 0),
            "issues": issues,
            "suggestions": suggestions,
            "details": {
                "has_title": bool(title),
                "has_meta_description": bool(meta_desc),
                "has_viewport": bool(meta_viewport),
                "h1_count": len(h1_tags),
                "og_tags_count": len(og_tags),
                "has_structured_data": bool(json_ld)
            }
        }
    
    def _check_performance(self, html: str, css: str, js: str) -> Dict:
        """Check performance best practices"""
        soup = BeautifulSoup(html, 'html.parser')
        
        score = 100
        issues = []
        suggestions = []
        
        # Check for lazy loading on images
        images = soup.find_all('img')
        images_without_lazy = [img for img in images if img.get('loading') != 'lazy']
        
        if len(images) > 3 and len(images_without_lazy) > 3:
            score -= 10
            issues.append(f"{len(images_without_lazy)} images not using lazy loading")
            suggestions.append("Add loading='lazy' to images below the fold")
        
        # Check for inline styles (should be minimal)
        elements_with_style = soup.find_all(style=True)
        if len(elements_with_style) > 10:
            score -= 5
            issues.append(f"{len(elements_with_style)} elements with inline styles")
            suggestions.append("Move inline styles to CSS file for better caching")
        
        # Check CSS size
        if len(css) > 50000:  # 50KB
            score -= 10
            issues.append("CSS file too large (> 50KB)")
            suggestions.append("Minify and optimize CSS")
        
        # Check JS size
        if len(js) > 100000:  # 100KB
            score -= 10
            issues.append("JavaScript file too large (> 100KB)")
            suggestions.append("Minify and optimize JavaScript")
        
        # Check for external scripts
        scripts = soup.find_all('script', src=True)
        if len(scripts) > 5:
            score -= 5
            issues.append(f"{len(scripts)} external scripts")
            suggestions.append("Reduce number of external scripts for better performance")
        
        # Check for async/defer on scripts
        scripts_without_async = [s for s in scripts if not s.get('async') and not s.get('defer')]
        if scripts_without_async:
            score -= 10
            issues.append(f"{len(scripts_without_async)} scripts blocking page load")
            suggestions.append("Add async or defer to script tags")
        
        # Check for font optimization
        if '@import' in css or '<link' in html and 'fonts.googleapis.com' in html:
            # Good - using web fonts
            pass
        else:
            score -= 5
            suggestions.append("Consider using web fonts for better typography")
        
        return {
            "score": max(score, 0),
            "issues": issues,
            "suggestions": suggestions,
            "details": {
                "total_images": len(images),
                "images_without_lazy": len(images_without_lazy),
                "inline_styles_count": len(elements_with_style),
                "css_size": len(css),
                "js_size": len(js),
                "external_scripts": len(scripts)
            }
        }
    
    def _check_content_quality(self, html: str, metadata: Dict = None) -> Dict:
        """Check content quality and placeholder detection"""
        soup = BeautifulSoup(html, 'html.parser')
        
        score = 100
        issues = []
        suggestions = []
        
        # Get all text content
        text_content = soup.get_text().lower()
        
        # Check for placeholder content
        placeholders = {
            'lorem ipsum': 'Lorem ipsum placeholder text',
            'company name': 'Generic "Company Name" placeholder',
            'business name': 'Generic "Business Name" placeholder',
            'your business': 'Generic "Your Business" placeholder',
            'example.com': 'Example.com email placeholder',
            'contact@example': 'Example email placeholder',
            'your email': 'Generic email placeholder',
            'your phone': 'Generic phone placeholder',
            '123-456-7890': 'Generic phone number',
            'placeholder': 'Placeholder text',
            'sample text': 'Sample text placeholder',
            'dummy text': 'Dummy text placeholder'
        }
        
        found_placeholders = []
        for placeholder, description in placeholders.items():
            if placeholder in text_content:
                count = text_content.count(placeholder)
                found_placeholders.append({
                    "text": placeholder,
                    "description": description,
                    "count": count
                })
                penalty = min(count * 10, 30)
                score -= penalty
                issues.append(f"Found placeholder: '{placeholder}' ({count} times)")
        
        if found_placeholders:
            suggestions.append("Replace all placeholder content with actual business information")
        
        # Check content length
        text_length = len(soup.get_text(strip=True))
        if text_length < 500:
            score -= 15
            issues.append("Content too short (< 500 characters)")
            suggestions.append("Add more descriptive content")
        
        # Check for business name from metadata
        if metadata:
            business_name = metadata.get('website_info', {}).get('questions_answers', {}).get('business_name')
            if business_name and business_name.lower() not in text_content:
                score -= 20
                issues.append(f"Business name '{business_name}' not found in content")
                suggestions.append("Include business name in the website content")
        
        return {
            "score": max(score, 0),
            "issues": issues,
            "suggestions": suggestions,
            "details": {
                "content_length": text_length,
                "placeholders_found": len(found_placeholders),
                "placeholder_details": found_placeholders
            }
        }
    
    def _check_design_quality(self, html: str, css: str) -> Dict:
        """Check design quality"""
        soup = BeautifulSoup(html, 'html.parser')
        
        score = 100
        issues = []
        suggestions = []
        
        # Check for responsive design (viewport meta tag)
        viewport = soup.find('meta', {'name': 'viewport'})
        if not viewport:
            score -= 20
            issues.append("Not mobile responsive (missing viewport meta tag)")
            suggestions.append("Add viewport meta tag for mobile responsiveness")
        
        # Check for media queries in CSS
        if '@media' not in css:
            score -= 15
            issues.append("No media queries found in CSS")
            suggestions.append("Add media queries for responsive design")
        
        # Check for modern CSS features
        modern_features = {
            'flexbox': 'display: flex' in css or 'display:flex' in css,
            'grid': 'display: grid' in css or 'display:grid' in css,
            'transitions': 'transition:' in css,
            'transforms': 'transform:' in css
        }
        
        features_used = sum(modern_features.values())
        if features_used < 2:
            score -= 10
            issues.append("Limited use of modern CSS features")
            suggestions.append("Use Flexbox, Grid, transitions for better design")
        
        # Check for color consistency (basic check)
        color_pattern = r'#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}|rgb\([^)]+\)|rgba\([^)]+\)'
        colors_found = re.findall(color_pattern, css + html)
        unique_colors = set(colors_found)
        
        if len(unique_colors) > 15:
            score -= 5
            issues.append(f"Too many colors used ({len(unique_colors)})")
            suggestions.append("Limit color palette to 5-7 colors for consistency")
        
        return {
            "score": max(score, 0),
            "issues": issues,
            "suggestions": suggestions,
            "details": {
                "is_responsive": bool(viewport),
                "has_media_queries": '@media' in css,
                "modern_features_used": features_used,
                "unique_colors": len(unique_colors)
            }
        }
    
    def generate_report(self, validation_results: Dict) -> str:
        """Generate human-readable quality report"""
        
        report = f"""
# 📊 QUALITY VALIDATION REPORT

## Overall Score: {validation_results['overall_score']}/100 (Grade: {validation_results['grade']})
**Status**: {'✅ PASSED' if validation_results['passed'] else '❌ FAILED'}

---

## 📋 Detailed Scores

"""
        
        for check_name, check_result in validation_results['checks'].items():
            status = "✅" if check_result['score'] >= 80 else "⚠️" if check_result['score'] >= 60 else "❌"
            report += f"### {status} {check_name.title()}: {check_result['score']}/100\n"
            
            if check_result['issues']:
                report += "\n**Issues:**\n"
                for issue in check_result['issues']:
                    report += f"- ❌ {issue}\n"
            
            if check_result['suggestions']:
                report += "\n**Suggestions:**\n"
                for suggestion in check_result['suggestions']:
                    report += f"- 💡 {suggestion}\n"
            
            report += "\n"
        
        report += """
---

## 🎯 Summary

"""
        
        if validation_results['passed']:
            report += "✅ **Website meets quality standards!**\n\n"
        else:
            report += f"❌ **Website needs improvement** (Score: {validation_results['overall_score']}, Required: {self.min_passing_score})\n\n"
        
        report += f"**Total Issues Found**: {len(validation_results['issues'])}\n"
        report += f"**Total Suggestions**: {len(validation_results['suggestions'])}\n"
        
        return report


# Singleton instance
quality_validator = QualityValidator()
