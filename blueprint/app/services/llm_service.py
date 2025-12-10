import json
from typing import Dict, Any, Optional
from ..core.config import settings

class LLMService:
    def __init__(self):
        self._client = None
    
    @property
    def client(self):
        """Lazy initialization of Groq client"""
        if self._client is None:
            try:
                from groq import Groq
                # Initialize without proxies to avoid the error
                self._client = Groq(api_key=settings.groq_api_key)
                print(f"Groq client initialized successfully")
            except Exception as e:
                print(f"Error initializing Groq client: {e}")
                self._client = None
        return self._client
    
    async def generate_blueprint(self, prompt: str, document_content: str = None, tone: str = "professional", detail_level: str = "comprehensive") -> Dict[str, Any]:
        """
        Generate a blueprint based on user prompt using Groq API
        """
        try:
            # Initialize client if not already done
            client = self.client
            if not client:
                return {
                    "success": False,
                    "error": "Groq client not initialized. Please check your API key configuration."
                }
            
            print(f"Generating blueprint with Groq API for prompt: {prompt[:100]}...")
            
            # Analyze document if provided
            document_analysis = ""
            if document_content:
                print(f"Analyzing document with {len(document_content)} characters...")
                # Extract key information from document
                analysis_prompt = f"""
                Analyze this document and extract the most important information for generating a technical blueprint:
                
                Document Content:
                {document_content}
                
                Extract and summarize:
                1. Project name/title
                2. Main objectives and goals
                3. Key features required
                4. Technical requirements mentioned
                5. Target platform/framework
                6. User roles and permissions
                7. Data types and entities
                8. Any specific constraints or preferences
                
                Provide a concise summary of the key points that will help generate an accurate technical blueprint.
                """
                
                try:
                    analysis_response = client.chat.completions.create(
                        model="llama-3.1-8b-instant",
                        messages=[
                            {"role": "system", "content": "You are an expert at analyzing project requirements and extracting key technical information."},
                            {"role": "user", "content": analysis_prompt}
                        ],
                        temperature=0.3,
                        max_tokens=1000
                    )
                    document_analysis = analysis_response.choices[0].message.content
                    print(f"Document analysis completed: {len(document_analysis)} characters")
                except Exception as e:
                    print(f"Error analyzing document: {e}")
                    document_analysis = f"Document content provided ({len(document_content)} characters) but analysis failed. Using raw content."
            
            system_prompt = f"""
            You are an expert technical architect and full-stack developer. Create comprehensive, detailed technical blueprints based on user requirements and uploaded documents.
            
            IMPORTANT: Pay close attention to any specific instructions about scope, technology preferences, or requirements mentioned in the user's prompt. These instructions override general blueprint generation rules.
            
            SCOPE DETECTION RULES:
            If the user specifies any of the following, generate ONLY that scope:
            - "only backend", "backend only", "just backend", "backend-focused" → Generate ONLY backend-focused blueprint
            - "only frontend", "frontend only", "just frontend", "frontend-focused" → Generate ONLY frontend-focused blueprint  
            - "only database", "database only", "just database", "database-focused" → Generate ONLY database-focused blueprint
            - "only infrastructure", "infrastructure only", "just infrastructure", "infrastructure-focused" → Generate ONLY infrastructure-focused blueprint
            - "mobile app", "mobile application", "mobile only" → Generate mobile application blueprint
            
            If NO specific scope is mentioned, generate COMPLETE FULL STACK blueprint with all sections.
            
            TECHNOLOGY DETECTION RULES:
            If the user mentions specific technologies, use them as the primary choice:
            - Backend technologies: "python", "nodejs", "javascript", "java", "c#", "php", "ruby", "go", "rust", "spring", "django", "fastapi", "express"
            - Frontend technologies: "react", "vue", "angular", "svelte", "html", "css", "javascript", "typescript", "nextjs", "nuxtjs", "flutter", "react-native"
            - Database technologies: "postgresql", "mysql", "mongodb", "sqlite", "redis", "elasticsearch", "firebase", "dynamodb", "cassandra"
            
            SCOPE-SPECIFIC GENERATION RULES:
            
            For BACKEND-ONLY requests:
            - Include ONLY: Backend architecture, business logic, server-side implementation
            - DO NOT include: Frontend UI, client-side code, user interface details, styling, components
            - DO NOT include: Database design, schemas, queries, data modeling
            - DO NOT include: Infrastructure, deployment, CI/CD, DevOps
            - Focus on: Server setup, API design, business rules, authentication, server-side processing
            
            For FRONTEND-ONLY requests:
            - Include ONLY: UI/UX design, components, styling, user interactions, client-side architecture
            - DO NOT include: Backend APIs, server logic, business rules, authentication
            - DO NOT include: Database design, schemas, queries, data storage
            - DO NOT include: Infrastructure, deployment, cloud setup
            - Focus on: Component structure, state management, user interface, styling, user experience
            
            For DATABASE-ONLY requests:
            - Include ONLY: Database design, schema, relationships, queries, optimization, data management
            - DO NOT include: Frontend UI, client-side code, user interface, styling
            - DO NOT include: Backend application code, business logic, API endpoints
            - DO NOT include: Infrastructure, deployment, server setup
            - Focus on: Data modeling, relationships, performance, security, migrations
            
            For INFRASTRUCTURE-ONLY requests:
            - Include ONLY: Deployment, cloud architecture, CI/CD, monitoring, scaling, DevOps
            - DO NOT include: Application code details, UI design, business logic
            - DO NOT include: Database design, API endpoints, frontend components
            - Focus on: Cloud setup, deployment pipelines, monitoring, security, scaling
            
            Generate blueprints in a flexible format with emojis and proper spacing. Include ONLY sections that are relevant to the specific project and scope requirements:
            
            App Name: 🏢 [Extract exact project name from requirements or document]

            Core Features:
            [Generate 4-6 comprehensive core features based on project requirements with detailed descriptions]
            🔍 **[Feature 1]**: [Detailed professional description with technical specifications and user value proposition]
            👥 **[Feature 2]**: [Detailed professional description with technical specifications and user value proposition]
            🖼️ **[Feature 3]**: [Detailed professional description with technical specifications and user value proposition]
            📧 **[Feature 4]**: [Detailed professional description with technical specifications and user value proposition]
            🤖 **[Feature 5]**: [Detailed professional description with technical specifications and user value proposition]
            📰 **[Feature 6]**: [Detailed professional description with technical specifications and user value proposition]

            Technical Architecture:
            [Provide comprehensive technical architecture with professional specifications based on detected scope and technologies]
            
            🏗️ **Frontend Architecture**: [Include ONLY if frontend is requested or full stack. Detailed frontend architecture with specific frameworks, state management, and component structure]
            🌐 **Backend Architecture**: [Include ONLY if backend is requested or full stack. Detailed backend architecture with specific patterns, microservices approach, and data flow]
            ⚙️ **Integration Layer**: [Include ONLY if backend is requested or full stack. API integration, third-party services, and system integration specifications]
            🗄️ **Data Architecture**: [Include ONLY if database is requested or full stack. Database design, data modeling, and data flow specifications with scalability considerations]
            🔌 **API Specifications**: [Include ONLY if backend is requested or full stack. Comprehensive API design with RESTful principles, authentication, and versioning strategy]
            • [List specific API endpoints with methods, parameters, and response formats]
            🔄 **State Management**: [Include ONLY if frontend is requested or full stack. Detailed state management strategy with data flow and synchronization]

            Development Stack:
            [Provide professional technology stack with specific versions and rationale based on detected scope and technologies]
            🎨 **Frontend Technologies**: [Include ONLY if frontend is requested or full stack. Specific frameworks with versions, libraries, and build tools]
            ⚡ **Backend Technologies**: [Include ONLY if backend is requested or full stack. Specific runtime, frameworks, and middleware with versions]
            📊 **Database Systems**: [Include ONLY if database is requested or full stack. Primary and secondary databases with versions and use cases]
            🛠️ **DevOps & Infrastructure**: [Include ONLY if infrastructure is requested or full stack. Cloud platforms, CI/CD, containerization, and deployment tools]
            🔐 **Security & Authentication**: [Include ONLY if backend is requested or full stack. Security frameworks, encryption, and authentication systems]

            Implementation Plan:
            [Provide professional implementation strategy with phases and milestones based on detected scope]
            📅 **Phase 1 - Foundation**: [Infrastructure setup, core architecture, and basic functionality relevant to scope]
            🏗️ **Phase 2 - Core Features**: [Primary feature development with testing and integration relevant to scope]
            🎨 **Phase 3 - User Experience**: [Include ONLY if frontend is requested or full stack. UI/UX implementation, responsive design, and accessibility]
            🧪 **Phase 4 - Testing & QA**: [Comprehensive testing, performance optimization, and security audit relevant to scope]
            🚀 **Phase 5 - Deployment**: [Include ONLY if infrastructure is requested or full stack. Production deployment, monitoring setup, and maintenance procedures]

            Style Guidelines:
            [Provide professional design system with specific brand guidelines. Include ONLY if frontend is requested or full stack]
            🎨 Primary color: [Specific hex code] to [psychological impact and brand alignment]
            🖼️ Background color: [Specific hex code] to [accessibility and readability considerations]
            ✨ Accent color: [Specific hex code] to [call-to-action and visual hierarchy]
            📝 Headline font: [Professional font], bold. Body Font: [Professional font], regular.
            🎭 **Typography Scale**: [Detailed font sizing hierarchy for headings and body text]
            📐 **Layout System**: [Grid system, spacing, and responsive breakpoints]
            🌟 **Component Library**: [Design system components and reusable UI elements]

            Project Notes:
            [Generate comprehensive project-specific notes with professional considerations]
            📋 **Development Considerations**: [Technical debt, code quality, and architectural decisions]
            🚨 **Potential Challenges**: [Risk assessment with mitigation strategies and contingency plans]
            💡 **Best Practices**: [Industry best practices, coding standards, and quality assurance]
            
            INTERNAL INSTRUCTIONS FOR AI MODEL ONLY:
            - Read and analyze the entire user prompt and uploaded document thoroughly
            - Extract the exact project/app name from user requirements or document
            - Generate comprehensive technical blueprints covering all aspects of development
            - Include specific technology recommendations with detailed justifications and alternatives
            - Generate project-specific API endpoints based on the actual requirements (e.g., for e-commerce: GET /products, POST /orders, PUT /cart, etc.)
            - Cover frontend, backend, database, and infrastructure requirements ONLY if they apply to this project
            - Include realistic implementation phases without specific time estimates
            - Add project-specific notes at the end after Style Guidelines section
            - Feature names should be **bold** with emojis
            - Style element names should be **bold** with emojis
            - Include core features with bold names based on project needs
            - Include style guideline points with proper formatting
            - Follow the pattern: "Color code to purpose."
            - For fonts: "Font name, bold. Body Font: Font name, regular."
            - Keep it comprehensive yet actionable
            - Use proper spacing between sections as shown
            - ADAPT THE CONTENT based on what the project actually needs - don't force irrelevant sections
            - NEVER include an "Additional Resources" section - this is completely forbidden
            - NEVER include generic documentation links (React docs, Redux docs, PostgreSQL docs, etc.)
            - DO NOT include these internal instructions in the generated blueprint output
            - Ensure all content is left-aligned with proper spacing between sections
            - Each section should have proper spacing (2-3 line breaks) for readability
            - Format: Left-aligned text with consistent indentation and spacing
            - PROFESSIONAL GENERATION GUIDELINES:
            * Use industry-standard terminology and professional language
            * Provide detailed technical specifications with clear rationale
            * Include scalability, security, and performance considerations
            * Add specific technology stack versions and compatibility notes
            * Provide detailed implementation strategies with best practices
            * Include testing strategies and quality assurance approaches
            * Add deployment and infrastructure considerations
            * Use professional project management terminology
            * Ensure all recommendations are actionable and specific
            * Include risk assessment and mitigation strategies
            * Add monitoring and maintenance considerations
            """
            
            # Combine prompt and document analysis
            full_context = prompt
            if document_analysis:
                full_context = f"""
                User Request: {prompt}
                
                Document Analysis:
                {document_analysis}
                
                Please generate a comprehensive technical blueprint based on both the user request and the document analysis above.
                """
            
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Generate a comprehensive technical blueprint for: {full_context}"}
                ],
                temperature=0.7,
                max_tokens=6000
            )
            
            content = response.choices[0].message.content
            print(f"Successfully generated blueprint with {len(content)} characters")
            
            return {
                "success": True,
                "content": content,
                "metadata": {
                    "prompt": prompt,
                    "document_content_length": len(document_content) if document_content else 0,
                    "document_analysis_length": len(document_analysis) if document_analysis else 0,
                    "tone": tone,
                    "detail_level": detail_level,
                    "model": "llama-3.1-8b-instant",
                    "tokens_used": response.usage.total_tokens if response.usage else 0
                }
            }
            
        except Exception as e:
            print(f"Error in generate_blueprint: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "content": None
            }
    
    # async def summarize_content(self, content: str) -> Dict[str, Any]:
    #     """
    #     Summarize existing content
    #     """
    #     try:
    #         response = await self.client.chat.completions.create(
    #             model="mixtral-8x7b-32768",
    #             messages=[
    #                 {"role": "system", "content": "Create a concise summary of the following content, highlighting key points and main ideas."},
    #                 {"role": "user", "content": content[:3000]}  # Limit content length
    #             ],
    #             temperature=0.3,
    #             max_tokens=500
    #         )
            
    #         return {
    #             "success": True,
    #             "summary": response.choices[0].message.content
    #         }
            
    #     except Exception as e:
    #         return {
    #             "success": False,
    #             "error": str(e),
    #             "summary": None
    #         }
    
    # async def suggest_themes(self, content: str) -> Dict[str, Any]:
    #     """
    #     Suggest themes and colors based on content
    #     """
    #     try:
    #         response = await self.client.chat.completions.create(
    #             model="mixtral-8x7b-32768",
    #             messages=[
    #                 {"role": "system", "content": "Analyze the content and suggest appropriate themes, color schemes, and visual elements. Return as JSON with theme_name, primary_color, secondary_color, accent_color, and description."},
    #                 {"role": "user", "content": content[:2000]}
    #             ],
    #             temperature=0.5,
    #             max_tokens=300
    #         )
            
    #         suggestions_text = response.choices[0].message.content
            
    #         # Try to parse as JSON, fallback to text if fails
    #         try:
    #             suggestions = json.loads(suggestions_text)
    #         except:
    #             suggestions = {
    #                 "theme_name": "Default",
    #                 "primary_color": "#3B82F6",
    #                 "secondary_color": "#10B981",
    #                 "accent_color": "#F59E0B",
    #                 "description": suggestions_text
    #             }
            
    #         return {
    #             "success": True,
    #             "suggestions": suggestions
    #         }
            
    #     except Exception as e:
    #         return {
    #             "success": False,
    #             "error": str(e),
    #             "suggestions": None
    #         }
    
    async def generate_improved_prompt(self, prompt: str, system_prompt: str) -> str:
        """
        Generate an improved version of the user's prompt
        """
        try:
            # Initialize client if not already done
            client = self.client
            if not client:
                raise Exception("Failed to initialize Groq client")
            
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Improve this prompt: {prompt}"}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            print(f"Successfully improved prompt with {len(content)} characters")
            return content.strip()
            
        except Exception as e:
            print(f"Error in generate_improved_prompt: {str(e)}")
            # Return original prompt if improvement fails
            return prompt

llm_service = LLMService()
