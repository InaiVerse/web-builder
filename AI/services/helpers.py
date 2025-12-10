import re
from typing import List, Dict, Any


def slugify(value: str) -> str:
    """Convert a string to a URL-friendly slug."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return cleaned or "feature"


def build_feature_payload(features: List[Any]) -> List[Dict[str, Any]]:
    """Build a list of feature dictionaries from feature inputs."""
    prepared: List[Dict[str, Any]] = []
    seen: Dict[str, int] = {}

    for feature in features:
        if not hasattr(feature, 'label') or not feature.label:
            continue

        base_key = slugify(feature.label)
        suffix = seen.get(base_key, 0)
        key = base_key if suffix == 0 else f"{base_key}-{suffix}"
        seen[base_key] = suffix + 1

        prepared.append({
            "key": key,
            "label": feature.label,
            "description": getattr(feature, 'description', None),
            "selected": getattr(feature, 'selected', True),
            "category": getattr(feature, 'category', None)
        })

    return prepared


def build_enhanced_prompt(base_prompt: str, metadata: Dict[str, Any]) -> str:
    """
    Build a comprehensive, production-ready prompt using PromptBuilder.
    
    This creates Builder.io-style prompts with:
    - Complete business context from Q&A
    - Industry-specific requirements
    - Design system guidelines
    - Animation & accessibility standards
    - SEO best practices
    - NO placeholder content allowed
    
    Args:
        base_prompt: Original user prompt
        metadata: Metadata dict from /api/save-metadata
        
    Returns:
        Comprehensive prompt for high-quality website generation
    """
    try:
        # Import PromptBuilder
        from AI.services.prompt_builder import prompt_builder
        
        # Extract pages required
        website_info = metadata.get('website_info', {})
        pages_required = website_info.get('pages_required')
        
        # Use PromptBuilder for comprehensive prompt generation
        enhanced_prompt = prompt_builder.build_initial_generation_prompt(
            user_prompt=base_prompt,
            metadata=metadata,
            pages_required=pages_required
        )
        
        print(f"✅ Enhanced prompt generated using PromptBuilder")
        print(f"📊 Prompt length: {len(enhanced_prompt)} characters")
        
        return enhanced_prompt
        
    except Exception as e:
        print(f"⚠️ Error using PromptBuilder, falling back to basic prompt: {e}")
        
        # Fallback to basic prompt if PromptBuilder fails
        website_info = metadata.get('website_info', {})
        theme = metadata.get('theme', {})
        features = metadata.get('features', [])
        
        prompt_parts = [
            f"# Original Request\n{base_prompt}\n",
            "\n# BUSINESS REQUIREMENTS\n"
        ]
        
        if website_info.get('business_type'):
            prompt_parts.append(f"**Business Type:** {website_info['business_type']}\n")
        
        if theme.get('primary_color'):
            prompt_parts.append(f"**Primary Color:** {theme['primary_color']}\n")
        
        # Add Q&A answers
        qa_dict = website_info.get('questions_answers', {})
        if qa_dict:
            prompt_parts.append("\n# USER-PROVIDED DETAILS\n")
            for q_id, qa_data in qa_dict.items():
                question = qa_data.get('question', 'Question')
                answer = qa_data.get('answer', 'N/A')
                if answer and answer != 'N/A':
                    prompt_parts.append(f"**Q:** {question}\n**A:** {answer}\n\n")
        
        return "".join(prompt_parts)
