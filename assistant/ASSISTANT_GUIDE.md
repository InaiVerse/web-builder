# WebDev Guide Assistant - User Guide

## Overview

The **WebDev Guide Assistant** is an AI-powered web development consultant that operates in two distinct phases to help you improve your website's design, layout, and functionality.

## Two-Phase Operation

### Phase 1: Advisory Mode (Default)

In Advisory Mode, the assistant acts as a **conversational consultant**, providing:
- Design suggestions and recommendations
- Color theory and typography advice
- UI/UX best practices
- Layout and spacing guidance
- Accessibility considerations

**Key Features:**
- ✅ Conversational, friendly responses
- ✅ Asks clarifying questions when needed
- ✅ Explains the "why" behind suggestions
- ✅ Maintains conversation context
- ❌ Does NOT output code or JSON

### Phase 2: Implementation Mode

Implementation Mode is activated **only when you explicitly request it** using trigger phrases. The assistant will then provide structured JSON with specific code changes.

**Trigger Phrases:**
- "Apply it"
- "Implement this"
- "Change it"
- "Make the change"
- "Do it"
- "Set it to [value]"

**Output Format:**
```json
{
  "action": "apply_change",
  "target_element": "button",
  "change_details": {
    "css_property": "background-color",
    "new_value": "red",
    "justification": "Increased visibility for the CTA button."
  }
}
```

## API Endpoint

### POST `/assistant/chat`

**Request Body:**
```json
{
  "message": "Your message to the assistant",
  "conversation_history": [
    {
      "role": "user",
      "content": "Previous user message"
    },
    {
      "role": "assistant",
      "content": "Previous assistant response"
    }
  ],
  "current_code": "<button class='cta'>Click Me</button>",
  "file_type": "html"
}
```

**Response:**
```json
{
  "mode": "advisory",
  "response": "I would suggest using a vibrant red color for your CTA button...",
  "code_change": null,
  "success": true,
  "error": null
}
```

## Example Conversations

### Example 1: Advisory Mode

**User:** "What color should I use for my call-to-action button?"

**Assistant (Advisory Mode):**
> "For a call-to-action button, I'd recommend using a **vibrant, high-contrast color** that stands out from your site's background. Here are some suggestions:
> 
> - **Red (#E53E3E)**: Creates urgency and draws immediate attention
> - **Orange (#DD6B20)**: Energetic and friendly, great for conversions
> - **Blue (#3182CE)**: Trustworthy and professional
> 
> What's your site's primary color scheme? That will help me suggest the best complementary CTA color."

---

### Example 2: Implementation Mode

**User:** "Okay, apply the red color you suggested."

**Assistant (Implementation Mode):**
```json
{
  "action": "apply_change",
  "target_element": "button.cta",
  "change_details": {
    "css_property": "background-color",
    "new_value": "#E53E3E",
    "justification": "Vibrant red creates urgency and draws attention to the CTA"
  }
}
```

**Got it! Applying the red color (#E53E3E) to your CTA button now.**

---

### Example 3: Multi-turn Conversation

**Turn 1:**
- **User:** "Is my font size too small for mobile?"
- **Assistant:** "Could you share your current font size? Generally, body text should be at least 16px on mobile for readability..."

**Turn 2:**
- **User:** "It's currently 14px"
- **Assistant:** "Yes, 14px is a bit small for mobile. I'd recommend increasing it to **16px** for body text. This improves readability and is better for accessibility..."

**Turn 3:**
- **User:** "Change it to 16px"
- **Assistant:** *(Returns JSON with the font-size change)*

## Integration Example

### Using with JavaScript/Fetch

```javascript
async function chatWithAssistant(message, history = []) {
  const response = await fetch('http://localhost:4000/assistant/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      message: message,
      conversation_history: history,
      current_code: document.getElementById('myCode').value,
      file_type: 'html'
    })
  });
  
  const data = await response.json();
  
  if (data.mode === 'implementation' && data.code_change) {
    // Apply the code change
    applyCodeChange(data.code_change);
  } else {
    // Display advisory response
    displayMessage(data.response);
  }
  
  return data;
}
```

### Using with Python/Requests

```python
import requests

def chat_with_assistant(message, history=None, current_code=None):
    url = "http://localhost:4000/assistant/chat"
    
    payload = {
        "message": message,
        "conversation_history": history or [],
        "current_code": current_code,
        "file_type": "html"
    }
    
    response = requests.post(url, json=payload)
    data = response.json()
    
    if data["mode"] == "implementation" and data["code_change"]:
        # Handle code change
        print(f"Applying change to {data['code_change']['target_element']}")
    else:
        # Display advisory response
        print(data["response"])
    
    return data
```

## Best Practices

### 1. Maintain Conversation History
Always send the conversation history to maintain context:
```javascript
let conversationHistory = [];

async function sendMessage(msg) {
  const response = await chatWithAssistant(msg, conversationHistory);
  
  // Update history
  conversationHistory.push({
    role: "user",
    content: msg
  });
  conversationHistory.push({
    role: "assistant",
    content: response.response
  });
}
```

### 2. Provide Code Context
When asking about specific elements, include the current code:
```javascript
const currentCode = `
<button class="cta-button">
  Click Me
</button>
`;

chatWithAssistant(
  "Should I add an icon to this button?",
  history,
  currentCode
);
```

### 3. Be Specific with Implementation Requests
Instead of vague requests, be explicit:
- ❌ "Make it better"
- ✅ "Apply the red color you suggested"
- ✅ "Change the font to 16px"

### 4. Ask Follow-up Questions
The assistant can provide more tailored advice if you engage in conversation:
```
User: "What color for my button?"
Assistant: "What's your site's primary color scheme?"
User: "Blue and white"
Assistant: "Perfect! I'd suggest an orange CTA button (#DD6B20) for strong contrast..."
```

## Error Handling

The assistant will return error information in the response:
```json
{
  "mode": "advisory",
  "response": "I apologize, but I encountered an error...",
  "code_change": null,
  "success": false,
  "error": "Error details here"
}
```

Always check the `success` field before processing the response.

## Limitations

- The assistant focuses on **front-end web development** (HTML, CSS, JavaScript)
- It provides **design and UX guidance**, not backend or database advice
- Implementation Mode only provides **structured change suggestions**, not full code generation
- For complete website generation, use the `/chat` endpoint instead

## Support

For issues or questions:
1. Check that your API key is configured (`GOOGLE_API_KEY` or `GEMINI_API_KEY`)
2. Verify the server is running on the correct port
3. Review the conversation history for context issues
4. Check the error field in the response for details

---

**Happy coding with your WebDev Guide Assistant! 🚀**
