from fastapi import FastAPI, Request, Path
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any
import requests
import os
from mistralai import Mistral
from dotenv import load_dotenv
import re
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
from example_agents import seed_example_agents
from prompt_templates import prompt_manager, AgentType, get_agent_prompt

load_dotenv()
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8002",
        "https://www.trademinutes.app",
        "https://trademinutes.app",
        "https://tmagenticai.onrender.com"
    ], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

TASKS_API_URL = "https://tmtask.onrender.com"

REGISTER_URL = "http://localhost:8084/api/auth/register"

MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGODB_DB", "MyClusterDB")
mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client[MONGO_DB]
workflows_collection = mongo_db["workflows"]
workflow_chats_collection = mongo_db["workflow_chats"]

# Root endpoint
@app.get("/")
@app.head("/")
async def root():
    return {"message": "TradeMinutes Agentic AI Service is running", "status": "healthy"}

# Health check endpoint
@app.get("/ping")
@app.head("/ping")
async def ping():
    return {"message": "pong", "status": "healthy"}

# Test endpoint to check environment variable
@app.get("/test")
async def test():
    mistral_key = os.getenv("MISTRAL_API_KEY")
    mongo_uri = os.getenv("MONGODB_URI")
    return {
        "message": "Test endpoint",
        "mistral_key_set": bool(mistral_key),
        "mongo_uri_set": bool(mongo_uri),
        "status": "healthy"
    }

# Preflight handler for CORS
@app.options("/{full_path:path}")
async def preflight_handler(full_path: str):
    return {"message": "OK"}

def extract_registration_credentials(text):
    # Try to extract email
    email_match = re.search(r"[\w\.-]+@[\w\.-]+", text)
    email = email_match.group(0) if email_match else None
    # Try to extract password (after 'password', 'password is', 'password:', etc.)
    password_match = re.search(r"password(?: is|:|=)?\s*([\S]+)", text, re.IGNORECASE)
    password = password_match.group(1) if password_match else None
    # Try to extract name after 'register', 'name', or 'as'
    name_match = re.search(r"(?:register|name|as)\s*(?:is|:|=)?\s*([A-Za-z ]+)", text, re.IGNORECASE)
    name = name_match.group(1).strip() if name_match else None
    # Fallback: if name is not found, try to get the first capitalized phrase
    if not name:
        name_match2 = re.search(r"([A-Z][a-z]+ [A-Z][a-z]+)", text)
        name = name_match2.group(1).strip() if name_match2 else None
    return name, email, password

def try_register(name, email, password):
    payload = {"name": name, "email": email, "password": password}
    try:
        res = requests.post(REGISTER_URL, json=payload)
        if res.ok:
            return res.json()
        else:
            return {"error": res.text}
    except Exception as e:
        return {"error": str(e)}

def fetch_tasks() -> List[Dict[str, Any]]:
    resp = requests.get(TASKS_API_URL)
    resp.raise_for_status()
    js = resp.json()
    return js.get("data", js)

def match_tasks(user_skills: List[str], message: str, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    keywords = {s.lower() for s in user_skills} | {w.lower() for w in message.split()}
    matches = []
    for t in tasks:
        text = f"{t.get('Category','')} {t.get('Title','')} {t.get('Description','')}`".lower()
        if any(k in text for k in keywords):
            matches.append(t)
    return matches

@app.post("/api/workflows")
async def save_workflow(request: Request):
    data = await request.json()
    user_id = request.headers.get("user-id", "demo-user")
    name = data.get("name")
    nodes = data.get("nodes")
    edges = data.get("edges")
    cover_image = data.get("coverImage")
    description = data.get("description")
    if not name or nodes is None or edges is None:
        return JSONResponse({"error": "Missing fields"}, status_code=400)
    workflow = {
        "userId": user_id,
        "name": name,
        "nodes": nodes,
        "edges": edges,
        "createdAt": datetime.utcnow(),
    }
    if cover_image:
        workflow["coverImage"] = cover_image
    if description:
        workflow["description"] = description
    result = workflows_collection.insert_one(workflow)
    workflow["id"] = str(result.inserted_id)
    workflow.pop("_id", None)
    if isinstance(workflow.get("createdAt"), datetime):
        workflow["createdAt"] = workflow["createdAt"].isoformat()
    return JSONResponse(workflow)

@app.put("/api/workflows/{workflow_id}")
async def update_workflow(workflow_id: str, request: Request):
    data = await request.json()
    update_fields = {}
    if "name" in data: update_fields["name"] = data["name"]
    if "nodes" in data: update_fields["nodes"] = data["nodes"]
    if "edges" in data: update_fields["edges"] = data["edges"]
    if "coverImage" in data: update_fields["coverImage"] = data["coverImage"]
    if "description" in data: update_fields["description"] = data["description"]
    # Never allow userId or createdAt to be updated/removed
    if not update_fields:
        return JSONResponse({"error": "No valid fields to update"}, status_code=400)
    result = workflows_collection.update_one(
        {"_id": ObjectId(workflow_id)},
        {"$set": update_fields}
    )
    if result.matched_count == 0:
        return JSONResponse({"error": "Workflow not found"}, status_code=404)
    return {"success": True}

@app.delete("/api/workflows/{workflow_id}")
async def delete_workflow(workflow_id: str, request: Request):
    user_id = request.headers.get("user-id", "demo-user")
    result = workflows_collection.delete_one({"_id": ObjectId(workflow_id), "userId": user_id})
    if result.deleted_count == 0:
        return JSONResponse({"error": "Workflow not found or not authorized"}, status_code=404)
    return {"success": True}

@app.get("/api/workflows")
async def list_workflows(request: Request):
    user_id = request.headers.get("user-id", "demo-user")
    workflows = list(workflows_collection.find({"userId": user_id}).sort("createdAt", -1))
    for wf in workflows:
        wf["id"] = str(wf["_id"])
        wf.pop("_id", None)
        # Serialize datetime fields
        if "createdAt" in wf and isinstance(wf["createdAt"], datetime):
            wf["createdAt"] = wf["createdAt"].isoformat()
    return JSONResponse(workflows, status_code=200)

@app.get("/api/workflows/public")
async def list_public_workflows():
    """Get all public workflows for the marketplace"""
    # Get all workflows sorted by creation date (newest first)
    workflows = list(workflows_collection.find({}).sort("createdAt", -1).limit(100))  # Limit to 100 for performance
    for wf in workflows:
        wf["id"] = str(wf["_id"])
        wf.pop("_id", None)
        # Remove sensitive user data but keep userId for identification
        # Serialize datetime fields
        if "createdAt" in wf and isinstance(wf["createdAt"], datetime):
            wf["createdAt"] = wf["createdAt"].isoformat()
    return JSONResponse(workflows, status_code=200)

@app.get("/api/workflows/{workflow_id}")
async def get_workflow_by_id(workflow_id: str):
    wf = workflows_collection.find_one({"_id": ObjectId(workflow_id)})
    if not wf:
        return JSONResponse({"error": "Workflow not found"}, status_code=404)
    wf["id"] = str(wf["_id"])
    wf.pop("_id", None)
    if "createdAt" in wf and isinstance(wf["createdAt"], datetime):
        wf["createdAt"] = wf["createdAt"].isoformat()
    return JSONResponse(wf)

class WorkflowExecutor:
    """Enhanced workflow executor that processes full DSL workflows"""
    
    def __init__(self, mistral_api_key: str):
        self.mistral_client = Mistral(api_key=mistral_api_key)
        self.variables = {}
        self.step_results = {}
    
    def execute_workflow(self, workflow: dict, user_input: str) -> dict:
        """Execute a complete workflow with proper DSL logic"""
        try:
            print(f"[DEBUG] Executing workflow: {workflow.get('name', 'Unknown')}")
            
            # Reset execution state
            self.variables = {"user_input": user_input}
            self.step_results = {}
            
            # Get nodes and edges
            nodes = workflow.get("nodes", [])
            edges = workflow.get("edges", [])
            
            # Sort nodes by execution order (follow edges)
            execution_order = self._get_execution_order(nodes, edges)
            print(f"[DEBUG] Execution order: {[n['id'] for n in execution_order]}")
            
            # Execute nodes in order
            final_output = None
            for node in execution_order:
                result = self._execute_node(node, user_input)
                if result is not None:
                    final_output = result
                    self.step_results[node['id']] = result
            
            return {
                "output": final_output or "Workflow completed successfully",
                "variables": self.variables,
                "step_results": self.step_results
            }
            
        except Exception as e:
            print(f"[ERROR] Workflow execution failed: {str(e)}")
            return {"error": f"Workflow execution failed: {str(e)}"}
    
    def _get_execution_order(self, nodes: list, edges: list) -> list:
        """Determine the correct execution order based on node connections"""
        # Simple topological sort - start with input nodes, follow edges
        node_map = {n['id']: n for n in nodes}
        in_degree = {n['id']: 0 for n in nodes}
        
        # Calculate in-degrees
        for edge in edges:
            if edge['target'] in in_degree:
                in_degree[edge['target']] += 1
        
        # Start with nodes that have no incoming edges
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        ordered_nodes = []
        
        while queue:
            current_id = queue.pop(0)
            if current_id in node_map:
                ordered_nodes.append(node_map[current_id])
                
                # Reduce in-degree for connected nodes
                for edge in edges:
                    if edge['source'] == current_id:
                        in_degree[edge['target']] -= 1
                        if in_degree[edge['target']] == 0:
                            queue.append(edge['target'])
        
        # If no proper order found, return nodes as-is
        return ordered_nodes if ordered_nodes else nodes
    
    def _execute_node(self, node: dict, user_input: str) -> str:
        """Execute a single node based on its type"""
        node_type = node.get('type')
        node_data = node.get('data', {})
        
        print(f"[DEBUG] Executing {node_type} node: {node.get('id')}")
        
        if node_type == 'inputNode':
            return self._execute_input_node(node_data, user_input)
        elif node_type == 'actionNode':
            return self._execute_action_node(node_data, user_input)
        elif node_type == 'outputNode':
            return self._execute_output_node(node_data)
        else:
            print(f"[WARNING] Unknown node type: {node_type}")
            return None
    
    def _execute_input_node(self, data: dict, user_input: str) -> str:
        """Execute input node - collect and store user input"""
        variable_name = data.get('variable', 'input')
        self.variables[variable_name] = user_input
        print(f"[DEBUG] Stored input '{user_input}' in variable '{variable_name}'")
        return user_input
    
    def _execute_action_node(self, data: dict, user_input: str) -> str:
        """Execute action node - generate AI content using dynamic prompts"""
        prompt_template = data.get('prompt', 'Process: {input}')
        model = data.get('model', 'mistral-small-latest')
        temperature = float(data.get('temperature', 0.7))
        
        print(f"[DEBUG] Executing action node with prompt template: {prompt_template[:100]}...")
        
        # Try to use dynamic prompt system based on detected agent type
        agent_type = self._detect_agent_type(prompt_template, data)
        
        if agent_type:
            try:
                # Extract variables from the current context
                variables = self._extract_prompt_variables(prompt_template, user_input)
                
                # Generate dynamic prompt
                dynamic_prompt = get_agent_prompt(agent_type, variables)
                
                print(f"[DEBUG] Using dynamic prompt system for agent type: {agent_type}")
                
                chat_resp = self.mistral_client.chat.complete(
                    model=dynamic_prompt.get('model', model),
                    messages=[
                        {"role": "system", "content": dynamic_prompt['system_message']},
                        {"role": "user", "content": dynamic_prompt['user_prompt']}
                    ],
                    temperature=dynamic_prompt.get('temperature', temperature)
                )
                
                result = chat_resp.choices[0].message.content if chat_resp.choices else "No response generated"
                print(f"[DEBUG] AI generated with dynamic prompt: {result[:100]}...")
                return result
                
            except Exception as e:
                print(f"[DEBUG] Dynamic prompt failed, falling back to legacy: {str(e)}")
        
        # Fallback to legacy prompt system
        prompt = self._replace_variables(prompt_template, user_input)
        system_message = self._get_system_message(data, prompt)
        
        print(f"[DEBUG] Using legacy prompt system")
        
        try:
            chat_resp = self.mistral_client.chat.complete(
                model=model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature
            )
            
            result = chat_resp.choices[0].message.content if chat_resp.choices else "No response generated"
            print(f"[DEBUG] AI generated: {result[:100]}...")
            return result
            
        except Exception as e:
            print(f"[ERROR] AI generation failed: {str(e)}")
            return f"Error generating content: {str(e)}"
    
    def _execute_output_node(self, data: dict) -> str:
        """Execute output node - format and return final result"""
        file_type = data.get('fileType', 'text')
        title = data.get('title', 'Output')
        
        # Get the last generated content
        if self.step_results:
            content = list(self.step_results.values())[-1]
            return f"📄 {title}\n\n{content}\n\n[Formatted as {file_type}]"
        
        return "No content to output"
    
    def _replace_variables(self, template: str, user_input: str) -> str:
        """Replace variables in template with actual values"""
        result = template
        
        # Replace common patterns
        result = result.replace("{input}", user_input)
        result = result.replace("{user_input}", user_input)
        result = result.replace("{topic}", user_input)
        
        # Replace stored variables
        for var_name, var_value in self.variables.items():
            result = result.replace(f"{{{var_name}}}", str(var_value))
        
        return result
    
    def _detect_agent_type(self, prompt_template: str, data: dict) -> str:
        """Detect agent type from prompt template and data"""
        prompt_lower = prompt_template.lower()
        
        # Check for specific agent patterns
        if any(word in prompt_lower for word in ['python', 'pep 8', 'docstring', 'import']):
            return "python_coder"
        elif any(word in prompt_lower for word in ['poem', 'poetry', 'verse', 'rhyme', 'imagery']):
            return "poem_writer"
        elif any(word in prompt_lower for word in ['blog', 'seo', 'headline', 'article']):
            return "blog_writer"
        elif any(word in prompt_lower for word in ['analyze', 'data', 'insights', 'statistical']):
            return "data_analyst"
        elif any(word in prompt_lower for word in ['study', 'learn', 'educational', 'concept']):
            return "study_assistant"
        elif any(word in prompt_lower for word in ['javascript', 'es6', 'web development']):
            return "javascript_coder"
        elif any(word in prompt_lower for word in ['story', 'narrative', 'character', 'plot']):
            return "story_writer"
        elif any(word in prompt_lower for word in ['email', 'subject line', 'professional']):
            return "email_assistant"
        
        return None
    
    def _extract_prompt_variables(self, prompt_template: str, user_input: str) -> dict:
        """Extract variables from the current context for dynamic prompts"""
        variables = {}
        
        # Always include user input as primary variable
        if 'requirements' in prompt_template.lower():
            variables['requirements'] = user_input
        elif 'topic' in prompt_template.lower():
            variables['topic'] = user_input
        elif 'data_description' in prompt_template.lower():
            variables['data_description'] = user_input
        elif 'purpose' in prompt_template.lower():
            variables['purpose'] = user_input
        elif 'prompt' in prompt_template.lower():
            variables['prompt'] = user_input
        else:
            variables['input'] = user_input
        
        # Extract additional variables from stored variables
        for var_name, var_value in self.variables.items():
            if var_name != 'user_input':  # Avoid duplication
                variables[var_name] = var_value
        
        # Add default values for common variables
        if 'audience' not in variables:
            variables['audience'] = 'general audience'
        if 'level' not in variables:
            variables['level'] = 'intermediate'
        if 'tone' not in variables:
            variables['tone'] = 'professional'
        if 'genre' not in variables:
            variables['genre'] = 'general'
        if 'analysis_goals' not in variables:
            variables['analysis_goals'] = 'identify key patterns and insights'
        
        return variables

    def _get_system_message(self, data: dict, prompt: str) -> str:
        """Generate appropriate system message based on the task (legacy fallback)"""
        # Detect agent type from prompt content
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ['poem', 'poetry', 'verse', 'rhyme']):
            return "You are a creative poet. Write beautiful, expressive poetry that captures emotions and imagery."
        elif any(word in prompt_lower for word in ['python', 'code', 'programming', 'script', 'function']):
            return "You are an expert Python programmer. Write clean, efficient, well-documented Python code with proper error handling."
        elif any(word in prompt_lower for word in ['story', 'narrative', 'tale', 'fiction']):
            return "You are a skilled storyteller. Create engaging, well-structured narratives with vivid descriptions and compelling characters."
        elif any(word in prompt_lower for word in ['analyze', 'analysis', 'data', 'report']):
            return "You are a data analyst. Provide thorough, insightful analysis with clear explanations and actionable insights."
        elif any(word in prompt_lower for word in ['blog', 'article', 'content', 'write']):
            return "You are a professional content writer. Create informative, engaging content that is well-structured and valuable to readers."
        else:
            return "You are a helpful AI assistant. Provide accurate, helpful responses that directly address the user's needs."

@app.post("/api/workflow-chat/{workflow_id}")
async def workflow_chat(workflow_id: str, request: Request):
    data = await request.json()
    print("[DEBUG] Incoming data:", data)
    user_input = data.get("input")
    user_id = request.headers.get("user-id", "demo-user")
    
    if not user_input:
        print("[DEBUG] Missing input")
        return JSONResponse({"error": "Missing input"}, status_code=400)
    
    # Fetch workflow from database
    wf = workflows_collection.find_one({"_id": ObjectId(workflow_id)})
    print("[DEBUG] Workflow lookup:", wf)
    if not wf:
        print("[DEBUG] Workflow not found")
        return JSONResponse({"error": "Workflow not found"}, status_code=404)
    
    # Check for Mistral API key
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        print("[DEBUG] Mistral API key not set.")
        return JSONResponse({"error": "Mistral API key not set."}, status_code=500)
    
    # Execute workflow using enhanced executor
    executor = WorkflowExecutor(api_key)
    result = executor.execute_workflow(wf, user_input)
    
    if "error" in result:
        return JSONResponse({"error": result["error"]}, status_code=500)
    
    # Save chat to DB
    workflow_chats_collection.insert_one({
        "workflow_id": workflow_id,
        "user_id": user_id,
        "messages": [
            {"role": "user", "content": user_input, "timestamp": datetime.utcnow()},
            {"role": "assistant", "content": result["output"], "timestamp": datetime.utcnow()}
        ],
        "execution_details": {
            "variables": result.get("variables", {}),
            "step_results": result.get("step_results", {})
        },
        "createdAt": datetime.utcnow()
    })
    
    return JSONResponse({"output": result["output"]})

@app.post("/api/seed-example-agents")
async def seed_example_agents_endpoint():
    """Seed the database with example AI agents"""
    try:
        seed_example_agents(workflows_collection)
        return JSONResponse({"message": "Example agents seeded successfully", "status": "success"})
    except Exception as e:
        return JSONResponse({"error": f"Failed to seed agents: {str(e)}"}, status_code=500)

@app.get("/api/prompt-templates")
async def get_prompt_templates():
    """Get all available prompt templates"""
    try:
        templates = prompt_manager.list_templates()
        return JSONResponse({"templates": templates, "status": "success"})
    except Exception as e:
        return JSONResponse({"error": f"Failed to get templates: {str(e)}"}, status_code=500)

@app.get("/api/prompt-templates/{agent_type}")
async def get_prompt_template(agent_type: str):
    """Get specific prompt template details"""
    try:
        agent_type_enum = AgentType(agent_type)
        template = prompt_manager.get_template(agent_type_enum)
        if not template:
            return JSONResponse({"error": "Template not found"}, status_code=404)
        
        return JSONResponse({
            "template": {
                "name": template.name,
                "system_message": template.system_message,
                "user_prompt_template": template.user_prompt_template,
                "variables": template.variables,
                "temperature": template.temperature,
                "description": template.description,
                "version": template.version
            },
            "status": "success"
        })
    except ValueError:
        return JSONResponse({"error": "Invalid agent type"}, status_code=400)
    except Exception as e:
        return JSONResponse({"error": f"Failed to get template: {str(e)}"}, status_code=500)

@app.post("/api/prompt-templates/{agent_type}/test")
async def test_prompt_template(agent_type: str, request: Request):
    """Test a prompt template with sample variables"""
    try:
        data = await request.json()
        variables = data.get("variables", {})
        
        # Generate prompt using the template
        prompt_data = get_agent_prompt(agent_type, variables)
        
        return JSONResponse({
            "generated_prompt": {
                "system_message": prompt_data["system_message"],
                "user_prompt": prompt_data["user_prompt"],
                "temperature": prompt_data["temperature"],
                "model": prompt_data["model"]
            },
            "variables_used": variables,
            "status": "success"
        })
    except Exception as e:
        return JSONResponse({"error": f"Failed to test template: {str(e)}"}, status_code=500)

@app.get("/api/workflow-chat-history/{workflow_id}")
async def get_chat_history(workflow_id: str, request: Request):
    user_id = request.headers.get("user-id", "demo-user")
    chats = list(workflow_chats_collection.find({"workflow_id": workflow_id, "user_id": user_id}).sort("createdAt", 1))
    messages = []
    for chat in chats:
        for m in chat["messages"]:
            # Convert datetime to isoformat
            if isinstance(m.get("timestamp"), datetime):
                m["timestamp"] = m["timestamp"].isoformat()
            messages.append(m)
    return {"messages": messages}

@app.delete("/api/workflow-chat-history/{workflow_id}")
async def delete_chat_history(workflow_id: str, request: Request):
    user_id = request.headers.get("user-id", "demo-user")
    result = workflow_chats_collection.delete_many({"workflow_id": workflow_id, "user_id": user_id})
    return {"deleted_count": result.deleted_count}

@app.post("/api/agentic-chat")
async def agentic_chat(request: Request):
    try:
        data = await request.json()
        message = data.get("message", "")
        user_skills = data.get("userSkills", [])

        api_key = os.getenv("MISTRAL_API_KEY")
        if not api_key:
            return JSONResponse({
                "reply": "Mistral API key not configured. Please set MISTRAL_API_KEY environment variable.", 
                "tasks": [],
                "error": "API_KEY_MISSING"
            }, status_code=500)

        try:
            client = Mistral(api_key=api_key)
            chat_resp = client.chat.complete(
                model="mistral-small-latest",
                messages=[
                    {"role": "system", "content": """
You are an autonomous agent for TradeMinutes. Answer user questions conversationally.
- If the user wants to register, reply with REGISTER_ACTION and the credentials in the format: name: Alice email: alice@example.com password: mypassword.
- If the user wants tasks, reply with 'TASK_SEARCH'.
- For other questions, answer helpfully and naturally.

Examples:
User: Who are you?
Assistant: I am TradeMinutes' autonomous agent, here to help you with tasks, registration, and more!

User: I want to register as Bob, bob@example.com, password123
Assistant: REGISTER_ACTION name: Bob email: bob@example.com password: password123

User: Show me available tasks
Assistant: TASK_SEARCH
"""},
                    {"role": "user", "content": message}
                ]
            )
            reply = chat_resp.choices[0].message.content
        except Exception as e:
            print(f"[ERROR] Mistral API error: {str(e)}")
            return JSONResponse({
                "reply": "Sorry, I'm having trouble connecting to the AI service right now. Please try again in a moment.",
                "tasks": [],
                "error": "API_ERROR"
            }, status_code=500)

        do_search = "TASK_SEARCH" in reply or any(w in message.lower() for w in ["task", "find", "show", "search"])
        reply = reply.replace("TASK_SEARCH", "").strip()

        tasks = []
        if do_search:
            try:
                all_tasks = fetch_tasks()
                tasks = match_tasks(user_skills, message, all_tasks)[:5]
                if not tasks and not reply:
                    reply = "No matching tasks found. Try different keywords or skills!"
            except Exception as e:
                print(f"[ERROR] Task fetch error: {str(e)}")
                reply += "\n\nNote: Unable to fetch tasks at the moment."

        # Registration action
        if "REGISTER_ACTION" in reply or "register" in message.lower():
            name, email, password = extract_registration_credentials(reply + " " + message)
            if name and email and password:
                try:
                    reg_result = try_register(name, email, password)
                    reply = f"Registration result: {reg_result}\nYou can now log in here: /login"
                    return JSONResponse({"reply": reply, "tasks": []})
                except Exception as e:
                    reply = f"Registration failed: {str(e)}"
                    return JSONResponse({"reply": reply, "tasks": []})
            else:
                reply = "Could not extract registration details. Please provide name, email, and password."
                return JSONResponse({"reply": reply, "tasks": []})

        return JSONResponse({"reply": reply, "tasks": tasks})
    
    except Exception as e:
        print(f"[ERROR] Unexpected error in agentic_chat: {str(e)}")
        return JSONResponse({
            "reply": "Sorry, something went wrong. Please try again.",
            "tasks": [],
            "error": "UNEXPECTED_ERROR"
        }, status_code=500)
