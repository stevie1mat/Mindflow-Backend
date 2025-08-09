from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import os
from mistralai import Mistral
from dotenv import load_dotenv
import json
import re
from datetime import datetime

load_dotenv()

app = FastAPI(title="Mindflow Builder API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080",
        "https://mindflow-builder.vercel.app",
        "https://mindflow-builder.netlify.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Mistral client
mistral_api_key = os.getenv("MISTRAL_API_KEY")
if mistral_api_key:
    mistral_client = Mistral(api_key=mistral_api_key)
else:
    mistral_client = None

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Mindflow Builder API is running",
        "status": "healthy",
        "version": "1.0.0"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "message": "API is healthy",
        "status": "healthy",
        "mistral_available": bool(mistral_client),
        "timestamp": datetime.utcnow().isoformat()
    }

# Preflight handler for CORS
@app.options("/{full_path:path}")
async def preflight_handler(full_path: str):
    return {"message": "OK"}

def parse_natural_language_to_dsl(message: str) -> Dict[str, Any]:
    """
    Parse natural language input and convert it to workflow DSL
    This is the core function that replaces the old /api/mistral-poem endpoint
    """
    
    # Intent classification patterns
    intent_patterns = {
        "blog_writing": ["blog", "article", "content", "write about", "post about"],
        "translation": ["translate", "translation", "convert to", "in spanish", "in french", "language"],
        "python_coding": ["python", "script", "function", "code", "programming", "algorithm"],
        "data_processing": ["data", "analyze", "process", "csv", "json", "database"],
        "email_automation": ["email", "send", "notify", "message", "contact"],
        "general": []
    }
    
    # Detect intent
    message_lower = message.lower()
    detected_intent = "general"
    confidence = 0.5
    
    for intent, keywords in intent_patterns.items():
        if any(keyword in message_lower for keyword in keywords):
            detected_intent = intent
            confidence = 0.8 + (len([k for k in keywords if k in message_lower]) * 0.05)
            confidence = min(confidence, 0.95)
            break
    
    # Extract entities
    entities = {
        "inputs": [],
        "outputs": [],
        "topics": [],
        "languages": []
    }
    
    # Extract topics (simple keyword extraction)
    topic_matches = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', message)
    entities["topics"] = list(set(topic_matches[:3]))  # Limit to 3 topics
    
    # Extract languages
    language_patterns = ["spanish", "french", "german", "italian", "portuguese", "chinese", "japanese"]
    for lang in language_patterns:
        if lang in message_lower:
            entities["languages"].append(lang.title())
    
    # Generate workflow steps based on intent
    steps = []
    dsl_commands = []
    
    if detected_intent == "blog_writing":
        steps = [
            {
                "id": 1,
                "command": "INPUT",
                "description": "Collect blog topic and requirements",
                "args": ["topic", "audience", "tone"]
            },
            {
                "id": 2,
                "command": "GENERATE",
                "description": "Create blog post with SEO optimization",
                "args": ["blog_content", "seo_keywords"]
            },
            {
                "id": 3,
                "command": "FORMAT",
                "description": "Format as HTML with proper headings",
                "args": ["html", "headings", "meta_tags"]
            },
            {
                "id": 4,
                "command": "OUTPUT",
                "description": "Export formatted blog post",
                "args": ["file", "blog.html"]
            }
        ]
        dsl_commands = [
            "WORKFLOW blog_writing {",
            "  INPUT topic, audience, tone",
            "  GENERATE blog_content FROM topic WITH seo_optimization",
            "  FORMAT blog_content AS html WITH headings",
            "  OUTPUT blog_content TO file('blog.html')",
            "}"
        ]
        entities["inputs"] = ["topic", "audience", "tone"]
        entities["outputs"] = ["blog_content", "html_file"]
    
    elif detected_intent == "translation":
        target_lang = entities["languages"][0] if entities["languages"] else "Spanish"
        steps = [
            {
                "id": 1,
                "command": "INPUT",
                "description": "Collect text to translate",
                "args": ["source_text", "target_language"]
            },
            {
                "id": 2,
                "command": "TRANSLATE",
                "description": f"Translate to {target_lang} with context preservation",
                "args": ["source_text", target_lang.lower(), "context_aware"]
            },
            {
                "id": 3,
                "command": "VALIDATE",
                "description": "Check translation accuracy and fluency",
                "args": ["translated_text", "quality_check"]
            },
            {
                "id": 4,
                "command": "OUTPUT",
                "description": "Export translated text",
                "args": ["translated_text", "comparison_view"]
            }
        ]
        dsl_commands = [
            "WORKFLOW translation {",
            f"  INPUT source_text, target_language = '{target_lang.lower()}'",
            "  TRANSLATE source_text TO target_language WITH context_preservation",
            "  VALIDATE translated_text FOR accuracy",
            "  OUTPUT translated_text WITH comparison_view",
            "}"
        ]
        entities["inputs"] = ["source_text", "target_language"]
        entities["outputs"] = ["translated_text", "comparison_view"]
    
    elif detected_intent == "python_coding":
        steps = [
            {
                "id": 1,
                "command": "INPUT",
                "description": "Collect coding requirements and specifications",
                "args": ["requirements", "language", "style"]
            },
            {
                "id": 2,
                "command": "GENERATE",
                "description": "Generate Python code with proper structure",
                "args": ["python_code", "docstrings", "type_hints"]
            },
            {
                "id": 3,
                "command": "VALIDATE",
                "description": "Check code syntax and PEP 8 compliance",
                "args": ["syntax_check", "pep8_validation"]
            },
            {
                "id": 4,
                "command": "TEST",
                "description": "Generate unit tests for the code",
                "args": ["unit_tests", "test_cases"]
            },
            {
                "id": 5,
                "command": "OUTPUT",
                "description": "Export code with tests and documentation",
                "args": ["python_file", "test_file", "readme"]
            }
        ]
        dsl_commands = [
            "WORKFLOW python_coding {",
            "  INPUT requirements, language = 'python', style = 'pep8'",
            "  GENERATE python_code FROM requirements WITH type_hints",
            "  VALIDATE python_code FOR syntax AND pep8_compliance",
            "  TEST python_code GENERATE unit_tests",
            "  OUTPUT python_code, unit_tests, documentation",
            "}"
        ]
        entities["inputs"] = ["requirements", "language", "style"]
        entities["outputs"] = ["python_code", "unit_tests", "documentation"]
    
    elif detected_intent == "data_processing":
        steps = [
            {
                "id": 1,
                "command": "INPUT",
                "description": "Load data source and define processing goals",
                "args": ["data_source", "format", "goals"]
            },
            {
                "id": 2,
                "command": "ANALYZE",
                "description": "Perform statistical analysis and pattern detection",
                "args": ["data_analysis", "statistics", "patterns"]
            },
            {
                "id": 3,
                "command": "VISUALIZE",
                "description": "Create charts and visualizations",
                "args": ["charts", "graphs", "dashboard"]
            },
            {
                "id": 4,
                "command": "REPORT",
                "description": "Generate comprehensive analysis report",
                "args": ["insights", "recommendations", "summary"]
            },
            {
                "id": 5,
                "command": "OUTPUT",
                "description": "Export analysis results and visualizations",
                "args": ["report", "charts", "processed_data"]
            }
        ]
        dsl_commands = [
            "WORKFLOW data_processing {",
            "  INPUT data_source, format, goals",
            "  ANALYZE data_source EXTRACT statistics, patterns",
            "  VISUALIZE analysis_results AS charts, dashboard",
            "  REPORT findings WITH insights, recommendations",
            "  OUTPUT report, charts, processed_data",
            "}"
        ]
        entities["inputs"] = ["data_source", "format", "goals"]
        entities["outputs"] = ["report", "charts", "processed_data"]
    
    elif detected_intent == "email_automation":
        steps = [
            {
                "id": 1,
                "command": "INPUT",
                "description": "Define email content and recipient details",
                "args": ["subject", "content", "recipients"]
            },
            {
                "id": 2,
                "command": "PERSONALIZE",
                "description": "Customize email content for each recipient",
                "args": ["personalized_content", "merge_fields"]
            },
            {
                "id": 3,
                "command": "SCHEDULE",
                "description": "Set up email delivery schedule",
                "args": ["send_time", "timezone", "batch_size"]
            },
            {
                "id": 4,
                "command": "SEND",
                "description": "Deliver emails with tracking",
                "args": ["email_delivery", "tracking", "analytics"]
            }
        ]
        dsl_commands = [
            "WORKFLOW email_automation {",
            "  INPUT subject, content, recipients",
            "  PERSONALIZE content FOR recipients WITH merge_fields",
            "  SCHEDULE delivery AT send_time WITH batch_processing",
            "  SEND personalized_emails WITH tracking_enabled",
            "}"
        ]
        entities["inputs"] = ["subject", "content", "recipients"]
        entities["outputs"] = ["email_delivery", "tracking_data"]
    
    else:  # general workflow
        steps = [
            {
                "id": 1,
                "command": "INPUT",
                "description": "Collect user requirements and context",
                "args": ["user_input", "context", "preferences"]
            },
            {
                "id": 2,
                "command": "PROCESS",
                "description": "Process input with AI assistance",
                "args": ["processed_content", "ai_enhancement"]
            },
            {
                "id": 3,
                "command": "OUTPUT",
                "description": "Deliver processed results",
                "args": ["final_output", "summary"]
            }
        ]
        dsl_commands = [
            "WORKFLOW general_processing {",
            "  INPUT user_input, context, preferences",
            "  PROCESS user_input WITH ai_enhancement",
            "  OUTPUT processed_content WITH summary",
            "}"
        ]
        entities["inputs"] = ["user_input", "context", "preferences"]
        entities["outputs"] = ["processed_content", "summary"]
    
    # Build final DSL string
    dsl_string = "\n".join(dsl_commands)
    
    return {
        "dsl": dsl_string,
        "steps": steps,
        "intent": {
            "type": detected_intent,
            "entities": entities
        },
        "confidence": confidence,
        "message": f"Generated {detected_intent.replace('_', ' ')} workflow with {len(steps)} steps"
    }

@app.post("/api/mistral-api")
async def mistral_api_endpoint(request: Request):
    """
    Main endpoint for Mindflow Builder natural language processing
    Replaces the old /api/mistral-poem endpoint with enhanced workflow generation
    """
    try:
        data = await request.json()
        message = data.get("message", "")
        
        if not message:
            return JSONResponse(
                {"error": "Message is required"},
                status_code=400
            )
        
        # Use fallback parsing if Mistral API is not available
        if not mistral_client:
            print("[WARNING] Mistral API not available, using fallback parser")
            result = parse_natural_language_to_dsl(message)
            return JSONResponse(result)
        
        # Enhanced prompt for workflow generation
        system_prompt = """You are an expert workflow automation assistant for Mindflow Builder. 
        Your task is to convert natural language descriptions into structured workflow steps and DSL code.
        
        Analyze the user's request and provide:
        1. Workflow intent classification (blog_writing, translation, python_coding, data_processing, email_automation, or general)
        2. Step-by-step workflow breakdown
        3. DSL code representation
        4. Entity extraction (inputs, outputs, topics, languages)
        5. Confidence score
        
        Always respond with valid JSON in this exact format:
        {
            "dsl": "WORKFLOW name { ... }",
            "steps": [{"id": 1, "command": "INPUT", "description": "...", "args": [...]}],
            "intent": {"type": "intent_name", "entities": {"inputs": [], "outputs": [], "topics": [], "languages": []}},
            "confidence": 0.85,
            "message": "Generated workflow description"
        }"""
        
        user_prompt = f"""Convert this request into a workflow: "{message}"
        
        Provide detailed steps that show how to accomplish this task using automation.
        Include proper DSL syntax and identify all relevant entities."""
        
        try:
            # Use Mistral AI for enhanced processing
            chat_response = mistral_client.chat.complete(
                model="mistral-small-latest",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3  # Lower temperature for more consistent JSON output
            )
            
            ai_response = chat_response.choices[0].message.content
            
            # Try to parse the AI response as JSON
            try:
                result = json.loads(ai_response)
                
                # Validate the response structure
                required_keys = ["dsl", "steps", "intent", "confidence"]
                if all(key in result for key in required_keys):
                    return JSONResponse(result)
                else:
                    print("[WARNING] AI response missing required keys, using fallback")
                    
            except json.JSONDecodeError:
                print("[WARNING] AI response not valid JSON, using fallback")
            
        except Exception as e:
            print(f"[ERROR] Mistral API error: {str(e)}")
        
        # Fallback to local parsing
        result = parse_natural_language_to_dsl(message)
        return JSONResponse(result)
        
    except Exception as e:
        print(f"[ERROR] Unexpected error in mistral_api_endpoint: {str(e)}")
        return JSONResponse(
            {"error": f"Internal server error: {str(e)}"},
            status_code=500
        )

# Additional utility endpoints

@app.get("/api/workflow-types")
async def get_workflow_types():
    """Get available workflow types and their descriptions"""
    workflow_types = {
        "blog_writing": {
            "name": "Blog Writing",
            "description": "Create SEO-optimized blog posts and articles",
            "example": "Write a blog post about sustainable energy"
        },
        "translation": {
            "name": "Translation",
            "description": "Translate text between different languages",
            "example": "Translate this text to Spanish"
        },
        "python_coding": {
            "name": "Python Coding",
            "description": "Generate Python code with tests and documentation",
            "example": "Create a Python function to sort a list"
        },
        "data_processing": {
            "name": "Data Processing",
            "description": "Analyze and visualize data with insights",
            "example": "Analyze sales data and create charts"
        },
        "email_automation": {
            "name": "Email Automation",
            "description": "Automate email campaigns and notifications",
            "example": "Send personalized welcome emails to new users"
        },
        "general": {
            "name": "General Workflow",
            "description": "Custom workflow for any automation task",
            "example": "Process customer feedback and generate reports"
        }
    }
    
    return JSONResponse({
        "workflow_types": workflow_types,
        "total_types": len(workflow_types)
    })

@app.post("/api/validate-dsl")
async def validate_dsl(request: Request):
    """Validate DSL syntax and structure"""
    try:
        data = await request.json()
        dsl_code = data.get("dsl", "")
        
        if not dsl_code:
            return JSONResponse(
                {"error": "DSL code is required"},
                status_code=400
            )
        
        # Basic DSL validation
        errors = []
        warnings = []
        
        # Check for basic structure
        if not dsl_code.strip().startswith("WORKFLOW"):
            errors.append("DSL must start with WORKFLOW declaration")
        
        if "{" not in dsl_code or "}" not in dsl_code:
            errors.append("DSL must have proper block structure with { }")
        
        # Check for common commands
        valid_commands = ["INPUT", "OUTPUT", "GENERATE", "PROCESS", "TRANSLATE", "ANALYZE", "VALIDATE", "TEST", "SEND", "SCHEDULE", "PERSONALIZE", "VISUALIZE", "REPORT", "FORMAT"]
        lines = dsl_code.split("\n")
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith("WORKFLOW") and not line in ["{", "}"]:
                command = line.split()[0] if line.split() else ""
                if command and command not in valid_commands:
                    warnings.append(f"Unknown command: {command}")
        
        is_valid = len(errors) == 0
        
        return JSONResponse({
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "message": "DSL validation completed"
        })
        
    except Exception as e:
        return JSONResponse(
            {"error": f"Validation error: {str(e)}"},
            status_code=500
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
