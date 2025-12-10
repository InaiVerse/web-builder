import markdown
import re
from typing import Dict, Any, List
from datetime import datetime

class MarkdownService:
    def __init__(self):
        self.md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc', 'nl2br'])
    
    def render_to_html(self, markdown_text: str) -> str:
        """
        Convert markdown to HTML
        """
        return self.md.convert(markdown_text)
    
    def extract_metadata(self, content: str) -> Dict[str, Any]:
        """
        Extract metadata from markdown content
        """
        metadata = {
            "word_count": len(content.split()),
            "char_count": len(content),
            "line_count": len(content.split('\n')),
            "has_code_blocks": bool(re.search(r'```', content)),
            "has_tables": bool(re.search(r'\|.*\|', content)),
            "has_links": bool(re.search(r'\[.*\]\(.*\)', content)),
            "headings": self._extract_headings(content),
            "last_modified": datetime.now().isoformat()
        }
        return metadata
    
    def _extract_headings(self, content: str) -> List[Dict[str, Any]]:
        """
        Extract heading structure from markdown
        """
        headings = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                title = line.lstrip('#').strip()
                headings.append({
                    "level": level,
                    "title": title,
                    "line": line_num,
                    "id": self._slugify(title)
                })
        
        return headings
    
    def _slugify(self, text: str) -> str:
        """
        Convert text to URL-friendly slug
        """
        # Convert to lowercase and replace spaces with hyphens
        slug = re.sub(r'[^\w\s-]', '', text.lower())
        slug = re.sub(r'[\s-]+', '-', slug)
        return slug.strip('-')
    
    def generate_toc(self, content: str) -> str:
        """
        Generate table of contents from headings
        """
        headings = self._extract_headings(content)
        if not headings:
            return ""
        
        toc_lines = ["## Table of Contents\n"]
        
        for heading in headings:
            indent = "  " * (heading["level"] - 1)
            toc_lines.append(f"{indent}- [{heading['title']}](#{heading['id']})")
        
        return "\n".join(toc_lines)
    
    def validate_markdown(self, content: str) -> Dict[str, Any]:
        """
        Validate markdown syntax and structure
        """
        issues = []
        warnings = []
        
        # Check for unclosed code blocks
        code_blocks = re.findall(r'```', content)
        if len(code_blocks) % 2 != 0:
            issues.append("Unclosed code block detected")
        
        # Check for malformed links
        malformed_links = re.findall(r'\[.*\]\(\s*\)', content)
        if malformed_links:
            warnings.append(f"Found {len(malformed_links)} empty links")
        
        # Check for very long lines
        lines = content.split('\n')
        long_lines = [i for i, line in enumerate(lines, 1) if len(line) > 120]
        if long_lines:
            warnings.append(f"Lines {long_lines[:5]} are very long (120+ characters)")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "suggestions": self._generate_suggestions(content)
        }
    
    def _generate_suggestions(self, content: str) -> List[str]:
        """
        Generate improvement suggestions
        """
        suggestions = []
        
        # Suggest adding TOC if no headings
        if not self._extract_headings(content):
            suggestions.append("Consider adding headings to improve structure")
        
        # Suggest adding code blocks if technical content
        if any(keyword in content.lower() for keyword in ['function', 'code', 'api', 'endpoint']):
            if not re.search(r'```', content):
                suggestions.append("Consider adding code blocks for technical content")
        
        # Suggest adding tables for structured data
        if 'data' in content.lower() and not re.search(r'\|.*\|', content):
            suggestions.append("Consider using tables to structure data")
        
        return suggestions

markdown_service = MarkdownService()
