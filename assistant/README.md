# 🤖 Interactive Assistant - Quick Start

## Run the Interactive Assistant

```bash
python assistant/test_assistant.py
```

## Features

✅ **Type your own questions** - No pre-written tests  
✅ **Automatic mode detection** - Advisory or Implementation  
✅ **Concise responses** - 2-3 sentences maximum  
✅ **Multi-language** - English, Hindi (हिंदी), Gujarati (ગુજરાતી)  

## Commands

- `/help` - Show help
- `/code` - Set code context
- `/clear` - Clear conversation history
- `/quit` - Exit

## Quick Examples

### English
```
You: What color for my CTA button?
💡 Advisory Mode
I'd recommend red (#E53E3E) or orange (#DD6B20). Red creates urgency for CTAs.

You: Change it to red
🔧 Implementation Mode
📝 Code Change: button → background-color: #E53E3E
```

### Hindi (हिंदी)
```
You: मेरे बटन के लिए कौन सा रंग?
💡 Advisory Mode
मैं लाल (#E53E3E) या नारंगी (#DD6B20) सुझाऊंगा। लाल रंग CTA के लिए बेहतर है।

You: इसे लाल में बदलें
🔧 Implementation Mode
📝 Code Change: button → background-color: #E53E3E
```

### Gujarati (ગુજરાતી)
```
You: મારા બટન માટે કયો રંગ?
💡 Advisory Mode
હું લાલ (#E53E3E) અથવા નારંગી (#DD6B20) સૂચવીશ. લાલ રંગ CTA માટે સારો છે.

You: તેને લાલમાં બદલો
🔧 Implementation Mode
📝 Code Change: button → background-color: #E53E3E
```

## Try It Now!

```bash
python assistant/test_assistant.py
```
