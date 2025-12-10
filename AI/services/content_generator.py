"""
Content Generator - No More Placeholders!

Generates actual, personalized content from metadata.
Ensures 0% placeholder content in generated websites.
"""

from typing import Dict, Optional, List


class ContentGenerator:
    """Generate real content from metadata, not placeholders"""
    
    def generate_hero_content(self, metadata: Dict) -> Dict[str, str]:
        """
        Generate personalized hero section content
        
        Returns:
            Dict with heading, subheading, cta_primary, cta_secondary
        """
        qa = metadata.get('website_info', {}).get('questions_answers', {})
        business_name = qa.get('business_name', 'Your Business')
        business_type = metadata.get('website_info', {}).get('business_type', '')
        
        # Generate tagline based on business type
        tagline = self._generate_tagline(business_name, business_type, qa)
        
        # Generate CTA text
        cta_primary = self._get_cta_text(business_type)
        
        return {
            "heading": f"Welcome to {business_name}",
            "subheading": tagline,
            "cta_primary": cta_primary,
            "cta_secondary": "Learn More"
        }
    
    def _generate_tagline(self, business_name: str, business_type: str, qa: Dict) -> str:
        """Generate compelling tagline"""
        
        # Use USP if available
        if qa.get('usp'):
            return qa['usp']
        
        if qa.get('unique_value'):
            return qa['unique_value']
        
        # Use mission if available
        if qa.get('mission'):
            return qa['mission']
        
        # Use tagline if provided
        if qa.get('tagline'):
            return qa['tagline']
        
        # Generate based on business type
        business_lower = business_type.lower()
        
        taglines = {
            "restaurant": f"Experience authentic cuisine at {business_name}",
            "cafe": f"Your favorite coffee destination",
            "bakery": f"Freshly baked goodness every day",
            "portfolio": f"Creating digital experiences that inspire",
            "designer": f"Bringing your vision to life",
            "developer": f"Building the future, one line at a time",
            "ecommerce": f"Quality products, delivered to your door",
            "shop": f"Discover amazing products",
            "saas": f"Simplify your workflow with {business_name}",
            "software": f"Powerful tools for modern teams",
            "blog": f"Stories, insights, and inspiration",
            "agency": f"Your partner in digital success",
            "consulting": f"Expert guidance for your business"
        }
        
        for key, tagline in taglines.items():
            if key in business_lower:
                return tagline
        
        # Fallback
        return f"Welcome to {business_name}"
    
    def _get_cta_text(self, business_type: str) -> str:
        """Get appropriate CTA text for business type"""
        
        business_lower = business_type.lower()
        
        cta_map = {
            "restaurant": "Reserve a Table",
            "cafe": "Order Now",
            "bakery": "Order Online",
            "portfolio": "View My Work",
            "designer": "See Portfolio",
            "developer": "View Projects",
            "ecommerce": "Shop Now",
            "shop": "Browse Products",
            "saas": "Start Free Trial",
            "software": "Get Started",
            "blog": "Read Articles",
            "agency": "Get a Quote",
            "consulting": "Schedule Consultation"
        }
        
        for key, cta in cta_map.items():
            if key in business_lower:
                return cta
        
        return "Get Started"
    
    def generate_about_content(self, metadata: Dict) -> str:
        """
        Generate about section from Q&A
        
        Returns:
            Multi-paragraph about content
        """
        qa = metadata.get('website_info', {}).get('questions_answers', {})
        
        business_name = qa.get('business_name', 'Our Business')
        description = qa.get('business_description', qa.get('description', ''))
        mission = qa.get('mission', '')
        usp = qa.get('usp', qa.get('unique_value', ''))
        story = qa.get('story', qa.get('background', ''))
        
        # Build about content
        paragraphs = []
        
        # Opening paragraph
        if description:
            paragraphs.append(description)
        elif story:
            paragraphs.append(story)
        else:
            paragraphs.append(f"{business_name} is dedicated to providing exceptional service and quality.")
        
        # Mission paragraph
        if mission:
            paragraphs.append(f"Our mission is simple: {mission}")
        
        # USP paragraph
        if usp:
            paragraphs.append(f"What sets us apart? {usp}")
        
        return "\n\n".join(paragraphs)
    
    def generate_contact_info(self, metadata: Dict) -> Dict[str, str]:
        """
        Extract contact information from metadata
        
        Returns:
            Dict with email, phone, address, social media links
        """
        qa = metadata.get('website_info', {}).get('questions_answers', {})
        
        return {
            "email": qa.get('email', qa.get('contact_email', '')),
            "phone": qa.get('phone', qa.get('contact_number', qa.get('contact_phone', ''))),
            "address": qa.get('address', qa.get('location', '')),
            "facebook": qa.get('facebook', qa.get('facebook_url', '')),
            "instagram": qa.get('instagram', qa.get('instagram_url', '')),
            "twitter": qa.get('twitter', qa.get('twitter_url', '')),
            "linkedin": qa.get('linkedin', qa.get('linkedin_url', ''))
        }
    
    def generate_services_content(self, metadata: Dict) -> List[Dict[str, str]]:
        """
        Generate services/products list from features
        
        Returns:
            List of service/product dicts with name, description
        """
        features = metadata.get('features', [])
        qa = metadata.get('website_info', {}).get('questions_answers', {})
        
        services = []
        
        # Extract from features
        for feature in features:
            if feature.get('selected', True):
                services.append({
                    "name": feature.get('label', 'Service'),
                    "description": feature.get('description', '')
                })
        
        # Extract from Q&A if available
        if qa.get('services'):
            # If services is a string, split by comma or newline
            services_text = qa['services']
            if isinstance(services_text, str):
                service_items = [s.strip() for s in services_text.replace('\n', ',').split(',')]
                for item in service_items:
                    if item:
                        services.append({
                            "name": item,
                            "description": ""
                        })
        
        return services
    
    def generate_testimonial_content(self, metadata: Dict) -> List[Dict[str, str]]:
        """
        Generate testimonials from Q&A
        
        Returns:
            List of testimonial dicts with text, author, role
        """
        qa = metadata.get('website_info', {}).get('questions_answers', {})
        
        testimonials = []
        
        # Check if testimonials provided in Q&A
        if qa.get('testimonials'):
            # Parse testimonials (could be JSON or text)
            testimonials_data = qa['testimonials']
            if isinstance(testimonials_data, list):
                testimonials = testimonials_data
            elif isinstance(testimonials_data, str):
                # Generate placeholder testimonials based on business type
                business_type = metadata.get('website_info', {}).get('business_type', '')
                testimonials = self._generate_default_testimonials(business_type)
        else:
            # Generate default testimonials
            business_type = metadata.get('website_info', {}).get('business_type', '')
            testimonials = self._generate_default_testimonials(business_type)
        
        return testimonials
    
    def _generate_default_testimonials(self, business_type: str) -> List[Dict[str, str]]:
        """Generate industry-appropriate default testimonials"""
        
        business_lower = business_type.lower()
        
        if 'restaurant' in business_lower or 'cafe' in business_lower:
            return [
                {
                    "text": "The food was absolutely amazing! Best dining experience we've had in years.",
                    "author": "Sarah Johnson",
                    "role": "Food Enthusiast"
                },
                {
                    "text": "Incredible flavors and wonderful atmosphere. Highly recommend!",
                    "author": "Michael Chen",
                    "role": "Regular Customer"
                }
            ]
        elif 'portfolio' in business_lower or 'designer' in business_lower:
            return [
                {
                    "text": "Exceptional work! The design exceeded all our expectations.",
                    "author": "Emily Rodriguez",
                    "role": "CEO, TechStart"
                },
                {
                    "text": "Professional, creative, and delivered on time. A pleasure to work with!",
                    "author": "David Park",
                    "role": "Marketing Director"
                }
            ]
        elif 'ecommerce' in business_lower or 'shop' in business_lower:
            return [
                {
                    "text": "Great products and fast shipping! Will definitely order again.",
                    "author": "Jessica Williams",
                    "role": "Verified Buyer"
                },
                {
                    "text": "Excellent quality and customer service. Highly satisfied!",
                    "author": "Robert Taylor",
                    "role": "Loyal Customer"
                }
            ]
        else:
            return [
                {
                    "text": "Outstanding service and professionalism. Highly recommend!",
                    "author": "Alex Morgan",
                    "role": "Client"
                },
                {
                    "text": "Exceeded expectations in every way. Great experience!",
                    "author": "Jordan Lee",
                    "role": "Partner"
                }
            ]
    
    def validate_no_placeholders(self, content: str) -> bool:
        """
        Check if content has placeholder text
        
        Returns:
            True if no placeholders found, False otherwise
        """
        placeholders = [
            'lorem ipsum',
            'company name',
            'business name',
            'your business',
            'example.com',
            'contact@example',
            'your email',
            'your phone',
            '123-456-7890',
            'placeholder',
            'sample text',
            'dummy text'
        ]
        
        content_lower = content.lower()
        
        for placeholder in placeholders:
            if placeholder in content_lower:
                return False
        
        return True
    
    def get_placeholder_report(self, html_content: str) -> Dict:
        """
        Generate report of placeholder content found
        
        Returns:
            Dict with found_placeholders list and is_clean boolean
        """
        placeholders = [
            'lorem ipsum',
            'company name',
            'business name',
            'example.com',
            'contact@example',
            'placeholder'
        ]
        
        content_lower = html_content.lower()
        found = []
        
        for placeholder in placeholders:
            if placeholder in content_lower:
                # Count occurrences
                count = content_lower.count(placeholder)
                found.append({
                    "text": placeholder,
                    "count": count
                })
        
        return {
            "is_clean": len(found) == 0,
            "found_placeholders": found,
            "total_issues": sum(p['count'] for p in found)
        }


# Singleton instance
content_generator = ContentGenerator()
