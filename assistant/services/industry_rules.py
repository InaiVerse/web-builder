"""
Industry Rules Engine - Business-type specific best practices

Provides tailored recommendations for:
- E-commerce: Trust badges, product schema, reviews
- SaaS: Pricing tables, free trial CTAs, social proof
- Portfolio: Case studies, testimonials, downloadable resume
- Music/Streaming: Audio players, playlist features, social sharing
- Restaurant: Reservations, menus, location maps
- And more...
"""
from typing import Dict, List, Any, Optional


class IndustryRules:
    """Industry-specific best practices and recommendations"""
    
    def __init__(self):
        # Industry-specific rules database
        self.rules = {
            "music": {
                "name": "Music & Streaming",
                "essential_features": [
                    {
                        "feature": "Audio Player with Controls",
                        "priority": "critical",
                        "description": "Implement a custom audio player with play/pause, volume, progress bar",
                        "impact": "Core functionality for music sites",
                        "examples": ["Spotify", "SoundCloud", "Apple Music"]
                    },
                    {
                        "feature": "Playlist Creation & Management",
                        "priority": "high",
                        "description": "Allow users to create, edit, and share playlists",
                        "impact": "Increases user engagement by 45%",
                        "examples": ["Spotify playlists", "YouTube Music"]
                    },
                    {
                        "feature": "Waveform Visualization",
                        "priority": "medium",
                        "description": "Visual representation of audio waveform",
                        "impact": "Modern, engaging UI - increases time on site by 30%",
                        "examples": ["SoundCloud", "Audacity"]
                    },
                    {
                        "feature": "Social Sharing Integration",
                        "priority": "high",
                        "description": "Share tracks/playlists on social media",
                        "impact": "Viral growth - 60% of new users come from shares",
                        "examples": ["Spotify share", "SoundCloud embeds"]
                    },
                    {
                        "feature": "Keyboard Shortcuts",
                        "priority": "medium",
                        "description": "Space to play/pause, arrow keys for seek, etc.",
                        "impact": "Power users love it - improves UX score by 25%",
                        "examples": ["YouTube", "Spotify"]
                    },
                    {
                        "feature": "Lazy Loading for Album Art",
                        "priority": "high",
                        "description": "Load images only when needed",
                        "impact": "Reduces initial load time by 40%",
                        "examples": ["Spotify", "Apple Music"]
                    }
                ],
                "design_recommendations": [
                    "Use dark theme (reduces eye strain for long listening sessions)",
                    "Large, touch-friendly controls (mobile-first approach)",
                    "Vibrant accent colors (red, purple, green) for energy",
                    "Album artwork as hero images",
                    "Smooth animations for play/pause transitions"
                ],
                "performance_tips": [
                    "Use audio streaming (not full file download)",
                    "Implement progressive loading",
                    "Cache frequently played tracks",
                    "Optimize image sizes (WebP format for album art)"
                ]
            },
            
            "ecommerce": {
                "name": "E-commerce & Online Store",
                "essential_features": [
                    {
                        "feature": "Product Schema Markup",
                        "priority": "critical",
                        "description": "Add structured data for rich snippets in search results",
                        "impact": "30% increase in organic traffic from Google",
                        "examples": ["Amazon", "eBay product pages"]
                    },
                    {
                        "feature": "Customer Reviews & Ratings",
                        "priority": "critical",
                        "description": "Display user reviews with star ratings",
                        "impact": "18% increase in conversion rate",
                        "examples": ["Amazon reviews", "Trustpilot"]
                    },
                    {
                        "feature": "Trust Badges & Security Seals",
                        "priority": "high",
                        "description": "Display SSL, payment security badges",
                        "impact": "Reduces cart abandonment by 15%",
                        "examples": ["Norton Secured", "PayPal Verified"]
                    },
                    {
                        "feature": "Abandoned Cart Recovery",
                        "priority": "high",
                        "description": "Email reminders for incomplete purchases",
                        "impact": "Recovers 10-15% of abandoned carts",
                        "examples": ["Shopify", "WooCommerce plugins"]
                    },
                    {
                        "feature": "High-Quality Product Images",
                        "priority": "critical",
                        "description": "Minimum 1000x1000px with zoom functionality",
                        "impact": "Reduces return rate by 20%",
                        "examples": ["Amazon zoom", "ASOS product images"]
                    },
                    {
                        "feature": "Live Chat Support",
                        "priority": "medium",
                        "description": "Real-time customer support",
                        "impact": "12% increase in sales",
                        "examples": ["Intercom", "Zendesk Chat"]
                    }
                ],
                "design_recommendations": [
                    "Clear, prominent 'Add to Cart' buttons (use contrasting colors)",
                    "Breadcrumb navigation for easy browsing",
                    "Sticky header with cart icon",
                    "Product filtering and sorting options",
                    "Mobile-optimized checkout (single page preferred)"
                ],
                "performance_tips": [
                    "Lazy load product images",
                    "Implement infinite scroll or pagination",
                    "Use CDN for product images",
                    "Optimize checkout flow (reduce steps)"
                ]
            },
            
            "saas": {
                "name": "SaaS & Software Products",
                "essential_features": [
                    {
                        "feature": "Pricing Comparison Table",
                        "priority": "critical",
                        "description": "Clear pricing tiers with feature comparison",
                        "impact": "Reduces sales cycle by 30%",
                        "examples": ["Stripe pricing", "Slack pricing"]
                    },
                    {
                        "feature": "Free Trial CTA",
                        "priority": "critical",
                        "description": "Prominent free trial button above the fold",
                        "impact": "40% of trials convert to paid",
                        "examples": ["Notion", "Figma"]
                    },
                    {
                        "feature": "Customer Logos (Social Proof)",
                        "priority": "high",
                        "description": "Display logos of well-known customers",
                        "impact": "Increases trust and conversion by 25%",
                        "examples": ["Salesforce", "HubSpot"]
                    },
                    {
                        "feature": "Product Demo Video",
                        "priority": "high",
                        "description": "Short (60-90s) explainer video",
                        "impact": "Increases conversion by 20%",
                        "examples": ["Loom", "Calendly"]
                    },
                    {
                        "feature": "Live Chat Widget",
                        "priority": "medium",
                        "description": "Instant support for prospects",
                        "impact": "15% increase in trial signups",
                        "examples": ["Intercom", "Drift"]
                    }
                ],
                "design_recommendations": [
                    "Clean, minimalist design (focus on product)",
                    "Use screenshots/mockups of actual product",
                    "Highlight key features with icons",
                    "Include case studies with metrics",
                    "Mobile-responsive dashboard previews"
                ],
                "performance_tips": [
                    "Fast loading landing page (under 2 seconds)",
                    "Optimize demo videos (use YouTube/Vimeo)",
                    "Lazy load testimonials and logos",
                    "Implement progressive web app features"
                ]
            },
            
            "portfolio": {
                "name": "Portfolio & Personal Brand",
                "essential_features": [
                    {
                        "feature": "Case Studies with Metrics",
                        "priority": "critical",
                        "description": "Showcase projects with measurable results",
                        "impact": "3x more likely to get hired",
                        "examples": ["Dribbble case studies", "Behance projects"]
                    },
                    {
                        "feature": "Client Testimonials with Photos",
                        "priority": "high",
                        "description": "Real testimonials with client headshots",
                        "impact": "Builds credibility and trust",
                        "examples": ["Designer portfolios", "Freelancer sites"]
                    },
                    {
                        "feature": "Downloadable Resume/CV",
                        "priority": "high",
                        "description": "PDF download option",
                        "impact": "Makes it easy for recruiters",
                        "examples": ["LinkedIn PDF export", "Portfolio sites"]
                    },
                    {
                        "feature": "Contact Form with Quick Response",
                        "priority": "critical",
                        "description": "Simple form with auto-reply",
                        "impact": "Increases inquiry response rate",
                        "examples": ["Netlify Forms", "Formspree"]
                    },
                    {
                        "feature": "Skills & Expertise Section",
                        "priority": "medium",
                        "description": "Visual representation of skills",
                        "impact": "Helps visitors quickly assess fit",
                        "examples": ["Skill bars", "Tag clouds"]
                    }
                ],
                "design_recommendations": [
                    "Hero section with professional photo",
                    "Grid layout for project showcase",
                    "Smooth scroll animations",
                    "Dark mode option (popular with designers)",
                    "Minimalist, content-focused design"
                ],
                "performance_tips": [
                    "Optimize portfolio images (WebP format)",
                    "Lazy load project images",
                    "Use thumbnail previews",
                    "Implement smooth page transitions"
                ]
            },
            
            "restaurant": {
                "name": "Restaurant & Food Service",
                "essential_features": [
                    {
                        "feature": "Online Reservation System",
                        "priority": "critical",
                        "description": "Table booking with date/time selection",
                        "impact": "40% of customers prefer online booking",
                        "examples": ["OpenTable", "Resy"]
                    },
                    {
                        "feature": "Menu with Prices & Images",
                        "priority": "critical",
                        "description": "Digital menu with high-quality food photos",
                        "impact": "Increases order value by 20%",
                        "examples": ["Restaurant websites", "DoorDash"]
                    },
                    {
                        "feature": "Location Map & Directions",
                        "priority": "high",
                        "description": "Embedded Google Maps",
                        "impact": "Essential for foot traffic",
                        "examples": ["Google Maps embed"]
                    },
                    {
                        "feature": "Hours of Operation",
                        "priority": "high",
                        "description": "Clear display of opening hours",
                        "impact": "Reduces phone inquiries by 30%",
                        "examples": ["Google Business hours"]
                    },
                    {
                        "feature": "Online Ordering Integration",
                        "priority": "medium",
                        "description": "Direct ordering or third-party integration",
                        "impact": "Additional revenue stream",
                        "examples": ["UberEats", "DoorDash integration"]
                    }
                ],
                "design_recommendations": [
                    "Large, appetizing food photography",
                    "Warm color scheme (reds, oranges, yellows)",
                    "Mobile-first design (70% of searches are mobile)",
                    "Click-to-call phone number",
                    "Instagram feed integration"
                ],
                "performance_tips": [
                    "Optimize food images (critical for mobile)",
                    "Fast loading menu page",
                    "Cache menu data",
                    "Use lazy loading for gallery images"
                ]
            }
        }
    
    def get_industry_recommendations(
        self,
        business_type: str,
        project_analysis: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Get industry-specific recommendations
        
        Args:
            business_type: Type of business (music, ecommerce, saas, etc.)
            project_analysis: Optional project analysis for context
            
        Returns:
            Industry-specific recommendations
        """
        business_type_lower = business_type.lower()
        
        # Find matching industry
        industry_data = None
        for key, data in self.rules.items():
            if key in business_type_lower or business_type_lower in key:
                industry_data = data
                break
        
        if not industry_data:
            return {
                "industry": "General",
                "recommendations": self._get_general_recommendations()
            }
        
        # Check which features are missing
        missing_features = []
        if project_analysis:
            missing_features = self._detect_missing_features(
                industry_data["essential_features"],
                project_analysis
            )
        
        return {
            "industry": industry_data["name"],
            "essential_features": industry_data["essential_features"],
            "missing_features": missing_features,
            "design_recommendations": industry_data["design_recommendations"],
            "performance_tips": industry_data["performance_tips"],
            "priority_actions": self._get_priority_actions(industry_data, missing_features)
        }
    
    def _detect_missing_features(
        self,
        essential_features: List[Dict],
        project_analysis: Dict
    ) -> List[Dict]:
        """Detect which essential features are missing from the project"""
        missing = []
        
        # Simple keyword-based detection (can be enhanced with ML)
        project_content = str(project_analysis).lower()
        
        for feature in essential_features:
            feature_keywords = feature["feature"].lower().split()
            
            # Check if any keywords are present
            found = any(keyword in project_content for keyword in feature_keywords)
            
            if not found:
                missing.append(feature)
        
        return missing
    
    def _get_priority_actions(
        self,
        industry_data: Dict,
        missing_features: List[Dict]
    ) -> List[Dict]:
        """Get prioritized action items"""
        actions = []
        
        # Sort missing features by priority
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        sorted_missing = sorted(
            missing_features,
            key=lambda x: priority_order.get(x.get("priority", "low"), 3)
        )
        
        for feature in sorted_missing[:5]:  # Top 5 priorities
            actions.append({
                "action": f"Implement {feature['feature']}",
                "priority": feature["priority"],
                "impact": feature["impact"],
                "description": feature["description"]
            })
        
        return actions
    
    def _get_general_recommendations(self) -> List[Dict]:
        """General recommendations for any website"""
        return [
            {
                "feature": "Mobile Responsiveness",
                "priority": "critical",
                "description": "Ensure site works perfectly on all devices",
                "impact": "60% of traffic is mobile"
            },
            {
                "feature": "Fast Loading Speed",
                "priority": "critical",
                "description": "Optimize for under 3 second load time",
                "impact": "53% of users abandon slow sites"
            },
            {
                "feature": "Clear Call-to-Action",
                "priority": "high",
                "description": "Prominent CTA buttons above the fold",
                "impact": "Increases conversion by 20-30%"
            },
            {
                "feature": "Contact Information",
                "priority": "high",
                "description": "Easy to find contact details",
                "impact": "Builds trust and credibility"
            }
        ]
    
    def get_all_industries(self) -> List[str]:
        """Get list of all supported industries"""
        return [data["name"] for data in self.rules.values()]


# Singleton instance
industry_rules = IndustryRules()
