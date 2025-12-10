"""
Test Enhanced Suggestion Mode

Tests the new professional-level suggestion features:
- Project analysis
- Multi-option suggestions
- Proactive recommendations
- Industry-specific guidance
"""
import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from assistant.services.assistant_service import assistant_service
from assistant.schemas.assistant_schemas import AssistantChatRequest, ConversationMessage


async def test_enhanced_suggestions():
    """Test enhanced suggestion mode with real project"""
    
    print("=" * 80)
    print("TESTING ENHANCED SUGGESTION MODE")
    print("=" * 80)
    
    # Test 1: Color suggestion with multi-options
    print("\n[TEST 1] Multi-Option Color Suggestions")
    print("-" * 80)
    
    request = AssistantChatRequest(
        message="What color should I use for my music player buttons?",
        conversation_history=[],
        project_id="89",  # The music project
        auto_load_context=True,
        interaction_type="text_to_text"
    )
    
    response = await assistant_service.chat(request)
    
    print(f"Mode: {response.mode}")
    print(f"Response: {response.response[:200]}...")
    
    if response.project_analysis:
        print(f"\n✅ Project Analysis:")
        print(f"  - Accessibility: {response.project_analysis['accessibility']['score']}/100")
        print(f"  - Performance: {response.project_analysis['performance']['performance_score']}/100")
        print(f"  - SEO: {response.project_analysis['seo']['score']}/100")
        print(f"  - Code Quality: {response.project_analysis['code_quality']['score']}/100")
    
    if response.multi_options:
        print(f"\n✅ Multi-Option Suggestions: {len(response.multi_options['options'])} options")
        for option in response.multi_options['options']:
            print(f"\n  Option {option['option_number']}: {option['title']}")
            print(f"    Value: {option['value']}")
            print(f"    Effort: {option['effort']} | Impact: {option['impact']}")
            print(f"    Pros: {len(option['pros'])} | Cons: {len(option['cons'])}")
    
    if response.proactive_suggestions:
        print(f"\n✅ Proactive Suggestions: {len(response.proactive_suggestions)} recommendations")
        for sugg in response.proactive_suggestions[:3]:  # Show top 3
            print(f"  - [{sugg['priority']}] {sugg['title']}")
            print(f"    {sugg['description']}")
    
    if response.industry_recommendations:
        print(f"\n✅ Industry Recommendations: {response.industry_recommendations['industry']}")
        print(f"  Missing Features: {len(response.industry_recommendations['missing_features'])}")
        print(f"  Priority Actions: {len(response.industry_recommendations['priority_actions'])}")
    
    # Test 2: General question (should still work)
    print("\n\n[TEST 2] General Advisory Question")
    print("-" * 80)
    
    request2 = AssistantChatRequest(
        message="How can I improve my website's performance?",
        conversation_history=[],
        project_id="89",
        auto_load_context=True,
        interaction_type="text_to_text"
    )
    
    response2 = await assistant_service.chat(request2)
    
    print(f"Mode: {response2.mode}")
    print(f"Response: {response2.response[:300]}...")
    
    if response2.proactive_suggestions:
        print(f"\n✅ Performance-related suggestions: {len(response2.proactive_suggestions)}")
    
    print("\n" + "=" * 80)
    print("TESTS COMPLETE")
    print("=" * 80)
    
    return response


if __name__ == "__main__":
    print("Starting enhanced suggestion mode tests...\n")
    asyncio.run(test_enhanced_suggestions())
