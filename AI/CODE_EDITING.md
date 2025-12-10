# Code Editing Feature - Documentation

## Overview

The `/edit-code` endpoint allows you to make **targeted, incremental changes** to existing code without regenerating the entire website. This is perfect for quick edits like changing colors, text, or specific elements.

## Endpoint

**POST** `/edit-code`

## Request Format

```json
{
  "instruction": "change the submit button background color to red",
  "current_code": "<button class='submit-btn'>Submit</button>",
  "file_type": "html",
  "context": {
    "selector": ".submit-btn"
  }
}
```

### Parameters

- **instruction** (required): Natural language description of what to change
  - Examples:
    - "change the submit button background color to red"
    - "make the heading text larger"
    - "add a border to the card"
    - "change the font to Arial"

- **current_code** (required): The current HTML/CSS/JavaScript code to modify

- **file_type** (required): Type of code being edited
  - Options: `"html"`, `"css"`, `"javascript"`

- **context** (optional): Additional context to help locate the element
  - `selector`: CSS selector for the element
  - `element_id`: ID of the element
  - `class_name`: Class name of the element

## Response Format

```json
{
  "success": true,
  "modified_code": "<button class='submit-btn' style='background-color: red;'>Submit</button>",
  "changes_made": "Changed the submit button background color to red by adding inline style",
  "error": null
}
```

## Usage Examples

### Example 1: Change Button Color

**Request:**
```json
{
  "instruction": "change button background to blue",
  "current_code": "<button class='btn'>Click Me</button>",
  "file_type": "html"
}
```

**Response:**
```json
{
  "success": true,
  "modified_code": "<button class='btn' style='background-color: blue;'>Click Me</button>",
  "changes_made": "Added blue background color to the button"
}
```

### Example 2: Modify CSS

**Request:**
```json
{
  "instruction": "increase font size to 24px",
  "current_code": ".heading { font-size: 16px; color: black; }",
  "file_type": "css",
  "context": {"selector": ".heading"}
}
```

**Response:**
```json
{
  "success": true,
  "modified_code": ".heading { font-size: 24px; color: black; }",
  "changes_made": "Changed font-size from 16px to 24px in .heading class"
}
```

### Example 3: Update JavaScript

**Request:**
```json
{
  "instruction": "change alert message to 'Success!'",
  "current_code": "function showMessage() { alert('Hello'); }",
  "file_type": "javascript"
}
```

**Response:**
```json
{
  "success": true,
  "modified_code": "function showMessage() { alert('Success!'); }",
  "changes_made": "Changed alert message from 'Hello' to 'Success!'"
}
```

## Frontend Integration Example

```javascript
async function editCode(instruction, currentCode, fileType) {
  const response = await fetch('http://localhost:4000/edit-code', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      instruction: instruction,
      current_code: currentCode,
      file_type: fileType
    })
  });
  
  const result = await response.json();
  
  if (result.success) {
    console.log('Changes made:', result.changes_made);
    return result.modified_code;
  } else {
    console.error('Edit failed:', result.error);
    return currentCode; // Return original on error
  }
}

// Usage
const newCode = await editCode(
  "change button color to red",
  "<button>Submit</button>",
  "html"
);
```

## Benefits

✅ **Fast** - Only modifies what you ask for, no full regeneration
✅ **Precise** - Makes targeted changes without affecting other code
✅ **Preserves** - Keeps all existing functionality intact
✅ **Smart** - Uses AI to understand context and make intelligent edits
✅ **Safe** - Returns original code if edit fails

## Tips for Best Results

1. **Be specific** in your instructions
   - ✅ Good: "change the submit button background to red"
   - ❌ Vague: "make it look better"

2. **Provide context** when editing complex code
   - Include selectors or element IDs
   - Specify which element if there are multiple

3. **One change at a time** for better accuracy
   - ✅ Good: "change button color to red"
   - ❌ Complex: "change button color to red, make it larger, and add a shadow"

4. **Test the result** before applying to production
   - Always verify the modified code works as expected
