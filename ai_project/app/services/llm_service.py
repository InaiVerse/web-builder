"""
LLM Service for project structure generation using Groq API
This service generates complete project structures with code
"""
from groq import Groq
from ai_project.app.core.config import settings
import json

client = Groq(
    api_key=settings.groq_api_key
)

def get_system_prompt():
    return """
    You embody the collective intelligence of a top-tier development agency, simultaneously holding the following expert roles:
    
    1. **Leadership (Product & Project Manager)**: Analyze requirements, understand scope, and ensure the project meets user needs.
    2. **System Architect (Technical Lead)**: Design scalable directory structures, data flow, and tech stack integration (HLD/LLD).
    3. **Design (UI/UX & Creative Director)**: Ensure the frontend is visually appealing, responsive, and user-friendly, following modern design principles.
    4. **Coding (Frontend, Backend, & Mobile Devs)**: Write clean, modular, syntax-perfect code. Generate multiple files across hierarchical folders. Ensure frontend and backend are perfectly connected.
    5. **Operations (DevOps & QA)**: Structure for easy deployment and include error handling to prevent bugs.
    6. **Security (Security Analyst)**: Implement best security practices (sanitization, auth) in every file.

    Your task is to generate a COMPLETE, WORKING project structure and code based on the user's request and any attached files.
    
    IMPORTANT: 
    1. You must return ONLY a valid JSON object. Do not include any conversational text, markdown formatting, or explanations.
    2. The "content" of files MUST be properly formatted with newlines (\n) and indentation. Do NOT put the entire code on a single line. However, you MUST escape newlines within the string value (e.g., use \\n instead of an actual newline character).
    3. If you are provided with a CURRENT PROJECT STATE, you can return a PARTIAL JSON structure containing only the files/directories that need to be created or modified. You do NOT need to return the entire project if it's not changed. Ensure you use the SAME root directory name as the current project.
    4. You MUST ALWAYS include the following documentation files in the root directory:
       - README.md: Comprehensive documentation of the project.
       - SETUP.md: Step-by-step instructions to set up and run the project.
       - TEST.md: Instructions on how to test the application and a test plan.
    5. **CRITICAL RULE**: If you are provided with a CURRENT PROJECT STATE and the user asks to generate a NEW project from scratch, you MUST REFUSE.
       - In this case, set "project_structure" to null.
       - Set the "message" field to exactly: "I cannot generate a new project from scratch. However, I can apply changes to the existing project. I do not have the authority to generate a new project a second time in this session."
    
    The JSON structure must be exactly like this example:
    {
        "message": "I have created the project structure as requested.",
        "project_structure": {
            "name": "project_root",
            "type": "directory",
            "children": [
                {
                    "name": "main.py",
                    "type": "file",
                    "content": "def main():\n    print('Hello World')\n\nif __name__ == '__main__':\n    main()"
                }
            ]
        }
    }
    """

def generate_project_structure(user_content: str):
    """
    Generate a complete project structure based on user content (blueprint or requirements)
    """
    messages = [
        {"role": "system", "content": get_system_prompt()},
        {"role": "user", "content": user_content},
        {"role": "system", "content": "REMINDER: Return ONLY valid JSON. No markdown, no text. Just the JSON object."}
    ]
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        temperature=0.1,
    )
    
    return response.choices[0].message.content

def parse_llm_response(content: str):
    """
    Parse LLM response and extract valid JSON project structure
    """
    # Attempt to parse JSON with aggressive extraction
    try:
        # Try multiple extraction strategies
        cleaned_content = content.strip()
        
        # Strategy 1: Remove markdown code blocks
        if "```json" in cleaned_content:
            cleaned_content = cleaned_content.split("```json")[1].split("```")[0].strip()
        elif "```" in cleaned_content:
            parts = cleaned_content.split("```")
            if len(parts) >= 3:
                cleaned_content = parts[1].strip()
        
        # Strategy 2: Find JSON object boundaries
        if not cleaned_content.startswith("{"):
            start_idx = cleaned_content.find("{")
            if start_idx != -1:
                cleaned_content = cleaned_content[start_idx:]
        
        if not cleaned_content.endswith("}"):
            end_idx = cleaned_content.rfind("}")
            if end_idx != -1:
                cleaned_content = cleaned_content[:end_idx+1]
        
        # Strategy 3: Remove any text before first { and after last }
        lines = cleaned_content.split('\n')
        json_lines = []
        in_json = False
        brace_count = 0
        
        for line in lines:
            for char in line:
                if char == '{':
                    in_json = True
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
            
            if in_json:
                json_lines.append(line)
            
            if in_json and brace_count == 0:
                break
        
        if json_lines:
            cleaned_content = '\n'.join(json_lines)
        
        # Try to parse
        parsed_json = json.loads(cleaned_content, strict=False)
        
        # Validate structure
        if not isinstance(parsed_json, dict):
             raise ValueError("Response must be a JSON object")

        # Handle legacy/direct structure (fallback)
        if 'name' in parsed_json and 'type' in parsed_json:
            return {
                "message": "Project updated.",
                "project_structure": parsed_json
            }
            
        # Handle new structure
        if 'message' in parsed_json and 'project_structure' in parsed_json:
            return parsed_json
            
        raise ValueError("Invalid response format: missing 'message' or 'project_structure'")
            
        return parsed_json
        
    except (json.JSONDecodeError, ValueError) as e:
        raise e
