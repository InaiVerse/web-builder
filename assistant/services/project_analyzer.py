"""
Project Analyzer Service - Deep analysis of web projects

Analyzes:
- Design System: Framework detection, color palette, typography
- Accessibility: WCAG 2.1 compliance, semantic HTML, ARIA
- Performance: File sizes, optimization opportunities
- SEO: Meta tags, structured data, semantic markup
- Code Quality: Best practices, consistency
"""
import re
from typing import Dict, List, Any, Optional
from pathlib import Path
import json


class ProjectAnalyzer:
    """Comprehensive project analysis for intelligent suggestions"""
    
    def __init__(self):
        # Color regex patterns
        self.hex_color_pattern = re.compile(r'#[0-9A-Fa-f]{3,6}')
        self.rgb_color_pattern = re.compile(r'rgba?\([^)]+\)')
        
    def analyze_project(self, project_files: Dict[str, str], metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Complete project analysis
        
        Args:
            project_files: Dict of {filename: content}
            metadata: Optional project metadata
            
        Returns:
            Comprehensive analysis report
        """
        return {
            "design_system": self.analyze_design_system(project_files),
            "accessibility": self.analyze_accessibility(project_files),
            "performance": self.analyze_performance(project_files),
            "seo": self.analyze_seo(project_files),
            "code_quality": self.analyze_code_quality(project_files),
            "overall_score": 0,  # Will be calculated
            "metadata": metadata
        }
    
    def analyze_design_system(self, files: Dict[str, str]) -> Dict[str, Any]:
        """Detect design framework and extract design tokens"""
        html_content = ' '.join([content for name, content in files.items() if name.endswith('.html')])
        css_content = files.get('styles.css', '') + files.get('style.css', '')
        
        # Detect framework
        framework = "Custom CSS"
        if "tailwindcss" in html_content or "cdn.tailwindcss.com" in html_content:
            framework = "Tailwind CSS"
        elif "bootstrap" in html_content.lower():
            framework = "Bootstrap"
        elif "bulma" in html_content.lower():
            framework = "Bulma"
        
        # Extract colors
        colors = self._extract_colors(css_content + html_content)
        
        # Extract fonts
        fonts = self._extract_fonts(html_content)
        
        # Check design consistency
        consistency_score = self._calculate_design_consistency(files)
        
        return {
            "framework": framework,
            "color_palette": colors,
            "typography": fonts,
            "consistency_score": consistency_score,
            "total_colors": len(colors),
            "total_fonts": len(fonts)
        }
    
    def analyze_accessibility(self, files: Dict[str, str]) -> Dict[str, Any]:
        """WCAG 2.1 compliance analysis"""
        issues = []
        warnings = []
        score = 100
        
        for filename, content in files.items():
            if not filename.endswith('.html'):
                continue
            
            # Check 1: Alt text for images
            img_tags = re.findall(r'<img[^>]*>', content, re.IGNORECASE)
            for img in img_tags:
                if 'alt=' not in img:
                    issues.append({
                        "file": filename,
                        "severity": "critical",
                        "issue": "Missing alt attribute on image",
                        "wcag": "1.1.1 Non-text Content (Level A)",
                        "fix": "Add descriptive alt text to all images"
                    })
                    score -= 10
            
            # Check 2: Semantic HTML
            if '<div class="header"' in content or '<div id="header"' in content:
                if '<header>' not in content:
                    warnings.append({
                        "file": filename,
                        "severity": "warning",
                        "issue": "Use semantic <header> instead of div",
                        "wcag": "1.3.1 Info and Relationships (Level A)",
                        "fix": "Replace <div class='header'> with <header>"
                    })
                    score -= 5
            
            if '<div class="nav"' in content or '<div id="nav"' in content:
                if '<nav>' not in content:
                    warnings.append({
                        "file": filename,
                        "severity": "warning",
                        "issue": "Use semantic <nav> instead of div",
                        "wcag": "1.3.1 Info and Relationships (Level A)",
                        "fix": "Replace <div class='nav'> with <nav>"
                    })
                    score -= 5
            
            # Check 3: Form labels
            input_tags = re.findall(r'<input[^>]*>', content, re.IGNORECASE)
            for input_tag in input_tags:
                if 'aria-label=' not in input_tag and 'id=' in input_tag:
                    input_id = re.search(r'id=["\']([^"\']+)["\']', input_tag)
                    if input_id:
                        label_pattern = f'<label[^>]*for=["\'{input_id.group(1)}["\']'
                        if not re.search(label_pattern, content):
                            warnings.append({
                                "file": filename,
                                "severity": "warning",
                                "issue": f"Input field missing associated label",
                                "wcag": "1.3.1 Info and Relationships (Level A)",
                                "fix": "Add <label> or aria-label to input fields"
                            })
                            score -= 3
            
            # Check 4: Heading hierarchy
            headings = re.findall(r'<h([1-6])[^>]*>', content)
            if headings:
                if headings[0] != '1':
                    warnings.append({
                        "file": filename,
                        "severity": "warning",
                        "issue": "Page should start with <h1>",
                        "wcag": "1.3.1 Info and Relationships (Level A)",
                        "fix": "Ensure proper heading hierarchy starting with h1"
                    })
                    score -= 5
            
            # Check 5: Button accessibility
            buttons = re.findall(r'<button[^>]*>([^<]*)</button>', content, re.IGNORECASE)
            for button in buttons:
                if not button.strip():  # Empty button
                    issues.append({
                        "file": filename,
                        "severity": "critical",
                        "issue": "Button with no text content",
                        "wcag": "2.4.4 Link Purpose (Level A)",
                        "fix": "Add descriptive text or aria-label to buttons"
                    })
                    score -= 8
            
            # Check 6: Language attribute
            if '<html' in content and 'lang=' not in content:
                issues.append({
                    "file": filename,
                    "severity": "critical",
                    "issue": "Missing lang attribute on <html>",
                    "wcag": "3.1.1 Language of Page (Level A)",
                    "fix": "Add lang='en' or appropriate language code to <html>"
                })
                score -= 10
        
        # Calculate WCAG level
        wcag_level = "AAA" if score >= 95 else "AA" if score >= 80 else "A" if score >= 60 else "Fail"
        
        return {
            "score": max(score, 0),
            "wcag_level": wcag_level,
            "critical_issues": [i for i in issues if i["severity"] == "critical"],
            "warnings": [w for w in warnings if w["severity"] == "warning"],
            "total_issues": len(issues),
            "total_warnings": len(warnings),
            "compliant": score >= 80
        }
    
    def analyze_performance(self, files: Dict[str, str]) -> Dict[str, Any]:
        """Performance analysis and optimization opportunities"""
        recommendations = []
        total_size = 0
        file_sizes = {}
        
        for filename, content in files.items():
            size = len(content.encode('utf-8'))
            total_size += size
            file_sizes[filename] = size
            
            # Check CSS size
            if filename.endswith('.css') and size > 30000:
                recommendations.append({
                    "type": "performance",
                    "priority": "high",
                    "file": filename,
                    "issue": f"Large CSS file ({size} bytes)",
                    "suggestion": "Consider minification or splitting into multiple files",
                    "potential_savings": f"~{int(size * 0.3)} bytes (30% reduction)"
                })
            
            # Check JS size
            if filename.endswith('.js') and size > 50000:
                recommendations.append({
                    "type": "performance",
                    "priority": "high",
                    "file": filename,
                    "issue": f"Large JavaScript file ({size} bytes)",
                    "suggestion": "Consider code splitting and lazy loading",
                    "potential_savings": f"~{int(size * 0.4)} bytes (40% reduction)"
                })
            
            # Check inline styles
            if filename.endswith('.html'):
                inline_styles = re.findall(r'style=["\'][^"\']+["\']', content)
                if len(inline_styles) > 10:
                    recommendations.append({
                        "type": "performance",
                        "priority": "medium",
                        "file": filename,
                        "issue": f"{len(inline_styles)} inline styles detected",
                        "suggestion": "Move inline styles to external CSS for better caching",
                        "potential_savings": "Improved cacheability"
                    })
                
                # Check for unoptimized images
                img_tags = re.findall(r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>', content)
                large_images = [img for img in img_tags if not any(ext in img.lower() for ext in ['.webp', '.svg'])]
                if large_images:
                    recommendations.append({
                        "type": "performance",
                        "priority": "medium",
                        "file": filename,
                        "issue": f"{len(large_images)} images not using modern formats",
                        "suggestion": "Convert images to WebP format for better compression",
                        "potential_savings": "~50-70% file size reduction"
                    })
        
        # Estimate load time (rough calculation)
        estimated_load_time = (total_size / 1000) * 0.1  # Rough estimate in seconds
        
        return {
            "total_size_bytes": total_size,
            "total_size_kb": round(total_size / 1024, 2),
            "estimated_load_time_seconds": round(estimated_load_time, 2),
            "file_sizes": file_sizes,
            "recommendations": recommendations,
            "performance_score": self._calculate_performance_score(total_size, recommendations)
        }
    
    def analyze_seo(self, files: Dict[str, str]) -> Dict[str, Any]:
        """SEO analysis and recommendations"""
        issues = []
        pages_analyzed = 0
        pages_with_meta = 0
        pages_with_title = 0
        
        for filename, content in files.items():
            if not filename.endswith('.html'):
                continue
            
            pages_analyzed += 1
            
            # Check title tag
            if '<title>' in content:
                pages_with_title += 1
                title_match = re.search(r'<title>([^<]+)</title>', content, re.IGNORECASE)
                if title_match:
                    title = title_match.group(1).strip()
                    if len(title) < 30 or len(title) > 60:
                        issues.append({
                            "file": filename,
                            "severity": "warning",
                            "issue": f"Title length ({len(title)} chars) not optimal",
                            "recommendation": "Keep titles between 30-60 characters"
                        })
            else:
                issues.append({
                    "file": filename,
                    "severity": "critical",
                    "issue": "Missing <title> tag",
                    "recommendation": "Add descriptive title tag to every page"
                })
            
            # Check meta description
            if 'name="description"' in content or 'name=\'description\'' in content:
                pages_with_meta += 1
            else:
                issues.append({
                    "file": filename,
                    "severity": "critical",
                    "issue": "Missing meta description",
                    "recommendation": "Add meta description (150-160 characters)"
                })
            
            # Check heading structure
            h1_count = len(re.findall(r'<h1[^>]*>', content, re.IGNORECASE))
            if h1_count == 0:
                issues.append({
                    "file": filename,
                    "severity": "warning",
                    "issue": "No <h1> heading found",
                    "recommendation": "Add one <h1> per page for better SEO"
                })
            elif h1_count > 1:
                issues.append({
                    "file": filename,
                    "severity": "warning",
                    "issue": f"Multiple <h1> headings ({h1_count})",
                    "recommendation": "Use only one <h1> per page"
                })
            
            # Check for Open Graph tags
            has_og = 'property="og:' in content
            if not has_og:
                issues.append({
                    "file": filename,
                    "severity": "info",
                    "issue": "Missing Open Graph tags",
                    "recommendation": "Add OG tags for better social media sharing"
                })
        
        seo_score = 100
        seo_score -= len([i for i in issues if i["severity"] == "critical"]) * 15
        seo_score -= len([i for i in issues if i["severity"] == "warning"]) * 5
        
        return {
            "score": max(seo_score, 0),
            "pages_analyzed": pages_analyzed,
            "pages_with_title": pages_with_title,
            "pages_with_meta_description": pages_with_meta,
            "issues": issues,
            "critical_issues": len([i for i in issues if i["severity"] == "critical"]),
            "warnings": len([i for i in issues if i["severity"] == "warning"])
        }
    
    def analyze_code_quality(self, files: Dict[str, str]) -> Dict[str, Any]:
        """Code quality and best practices analysis"""
        suggestions = []
        
        for filename, content in files.items():
            if filename.endswith('.html'):
                # Check for deprecated tags
                deprecated_tags = ['<font', '<center', '<marquee', '<blink']
                for tag in deprecated_tags:
                    if tag in content.lower():
                        suggestions.append({
                            "file": filename,
                            "type": "code_quality",
                            "issue": f"Deprecated tag {tag} found",
                            "suggestion": "Use modern CSS for styling instead"
                        })
                
                # Check for inline event handlers
                inline_events = re.findall(r'on\w+=["\'][^"\']+["\']', content)
                if inline_events:
                    suggestions.append({
                        "file": filename,
                        "type": "code_quality",
                        "issue": f"{len(inline_events)} inline event handlers found",
                        "suggestion": "Use addEventListener in external JS for better separation of concerns"
                    })
            
            elif filename.endswith('.css'):
                # Check for !important overuse
                important_count = content.count('!important')
                if important_count > 5:
                    suggestions.append({
                        "file": filename,
                        "type": "code_quality",
                        "issue": f"Excessive use of !important ({important_count} times)",
                        "suggestion": "Refactor CSS specificity instead of using !important"
                    })
        
        quality_score = 100 - (len(suggestions) * 5)
        
        return {
            "score": max(quality_score, 0),
            "suggestions": suggestions,
            "total_issues": len(suggestions)
        }
    
    # Helper methods
    
    def _extract_colors(self, content: str) -> List[str]:
        """Extract unique colors from CSS/HTML"""
        hex_colors = set(self.hex_color_pattern.findall(content))
        rgb_colors = set(self.rgb_color_pattern.findall(content))
        
        # Normalize hex colors to 6 digits
        normalized_hex = []
        for color in hex_colors:
            if len(color) == 4:  # #RGB
                normalized_hex.append(f"#{color[1]*2}{color[2]*2}{color[3]*2}")
            else:
                normalized_hex.append(color.upper())
        
        return sorted(list(set(normalized_hex))) + sorted(list(rgb_colors))
    
    def _extract_fonts(self, html_content: str) -> List[str]:
        """Extract font families from HTML"""
        fonts = set()
        
        # Check for Google Fonts
        google_fonts = re.findall(r'family=([^&"\']+)', html_content)
        for font in google_fonts:
            fonts.add(font.replace('+', ' '))
        
        # Check for font-family in inline styles
        inline_fonts = re.findall(r'font-family:\s*([^;"\']+)', html_content)
        for font in inline_fonts:
            fonts.add(font.strip())
        
        return sorted(list(fonts))
    
    def _calculate_design_consistency(self, files: Dict[str, str]) -> int:
        """Calculate design consistency score (0-100)"""
        # Simple heuristic: fewer unique colors and fonts = more consistent
        css_content = files.get('styles.css', '') + files.get('style.css', '')
        html_content = ' '.join([content for name, content in files.items() if name.endswith('.html')])
        
        colors = self._extract_colors(css_content + html_content)
        fonts = self._extract_fonts(html_content)
        
        # Ideal: 3-5 colors, 1-2 fonts
        color_score = 100 if len(colors) <= 5 else max(0, 100 - (len(colors) - 5) * 10)
        font_score = 100 if len(fonts) <= 2 else max(0, 100 - (len(fonts) - 2) * 15)
        
        return int((color_score + font_score) / 2)
    
    def _calculate_performance_score(self, total_size: int, recommendations: List[Dict]) -> int:
        """Calculate performance score (0-100)"""
        # Base score
        score = 100
        
        # Penalize large total size
        if total_size > 500000:  # 500KB
            score -= 30
        elif total_size > 300000:  # 300KB
            score -= 20
        elif total_size > 150000:  # 150KB
            score -= 10
        
        # Penalize based on recommendations
        high_priority = len([r for r in recommendations if r.get("priority") == "high"])
        medium_priority = len([r for r in recommendations if r.get("priority") == "medium"])
        
        score -= high_priority * 15
        score -= medium_priority * 5
        
        return max(score, 0)


# Singleton instance
project_analyzer = ProjectAnalyzer()
