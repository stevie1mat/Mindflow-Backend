"""
Example AI Agent Workflows for TradeMinutes

This file contains pre-built agent workflows that can be imported into the system.
Each agent is designed for a specific purpose and demonstrates different workflow patterns.
"""

from datetime import datetime
from bson import ObjectId

# Example Agent Workflows
EXAMPLE_AGENTS = [
    {
        "_id": ObjectId(),
        "name": "🎭 Poetry Generator",
        "description": "Creates beautiful poems on any topic with various styles",
        "category": "creative",
        "coverImage": "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=400",
        "nodes": [
            {
                "id": "input-1",
                "type": "inputNode", 
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "Poetry Topic",
                    "variable": "topic",
                    "inputType": "text",
                    "placeholder": "Enter a topic for your poem",
                    "description": "What would you like the poem to be about?"
                }
            },
            {
                "id": "action-1",
                "type": "actionNode",
                "position": {"x": 450, "y": 100}, 
                "data": {
                    "label": "Generate Poem",
                    "prompt": "Write a beautiful, creative poem about {topic}. Use vivid imagery, emotional depth, and consider different poetic forms like sonnets, haikus, or free verse. Make it meaningful and engaging.",
                    "model": "mistral-small-latest",
                    "temperature": 0.8,
                    "title": "AI Poem Generator"
                }
            },
            {
                "id": "output-1", 
                "type": "outputNode",
                "position": {"x": 800, "y": 100},
                "data": {
                    "label": "Formatted Poem",
                    "fileType": "text",
                    "title": "Your Beautiful Poem",
                    "description": "Poetry formatted and ready to share"
                }
            }
        ],
        "edges": [
            {"id": "e1-2", "source": "input-1", "target": "action-1", "animated": True},
            {"id": "e2-3", "source": "action-1", "target": "output-1", "animated": True}
        ],
        "createdAt": datetime.utcnow(),
        "userId": "system",
        "isPublic": True,
        "tags": ["poetry", "creative", "writing"]
    },
    
    {
        "_id": ObjectId(),
        "name": "🐍 Python Code Writer",
        "description": "Generates clean, well-documented Python code for any task",
        "category": "programming",
        "coverImage": "https://images.unsplash.com/photo-1526379095098-d400fd0bf935?w=400",
        "nodes": [
            {
                "id": "input-1",
                "type": "inputNode",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "Code Requirements",
                    "variable": "requirements",
                    "inputType": "textarea",
                    "placeholder": "Describe what Python code you need",
                    "description": "What should the Python code do?"
                }
            },
            {
                "id": "action-1", 
                "type": "actionNode",
                "position": {"x": 450, "y": 100},
                "data": {
                    "label": "Generate Python Code",
                    "prompt": "Write clean, efficient Python code for: {requirements}\n\nRequirements:\n- Include proper imports\n- Add clear docstrings and comments\n- Use proper error handling\n- Follow PEP 8 style guidelines\n- Include example usage if applicable\n- Make it production-ready",
                    "model": "mistral-small-latest", 
                    "temperature": 0.3,
                    "title": "Python Code Generator"
                }
            },
            {
                "id": "output-1",
                "type": "outputNode", 
                "position": {"x": 800, "y": 100},
                "data": {
                    "label": "Python Code",
                    "fileType": "python",
                    "title": "Generated Python Code",
                    "description": "Ready-to-use Python code with documentation"
                }
            }
        ],
        "edges": [
            {"id": "e1-2", "source": "input-1", "target": "action-1", "animated": True},
            {"id": "e2-3", "source": "action-1", "target": "output-1", "animated": True}
        ],
        "createdAt": datetime.utcnow(),
        "userId": "system",
        "isPublic": True,
        "tags": ["python", "programming", "code", "development"]
    },
    
    {
        "_id": ObjectId(),
        "name": "📝 Blog Post Writer",
        "description": "Creates engaging, SEO-optimized blog posts on any topic",
        "category": "content",
        "coverImage": "https://images.unsplash.com/photo-1486312338219-ce68e2c6b81d?w=400",
        "nodes": [
            {
                "id": "input-1",
                "type": "inputNode",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "Blog Topic",
                    "variable": "topic",
                    "inputType": "text", 
                    "placeholder": "Enter your blog post topic",
                    "description": "What should the blog post be about?"
                }
            },
            {
                "id": "input-2",
                "type": "inputNode",
                "position": {"x": 100, "y": 250},
                "data": {
                    "label": "Target Audience",
                    "variable": "audience",
                    "inputType": "text",
                    "placeholder": "e.g., beginners, professionals, general audience",
                    "description": "Who is your target audience?"
                }
            },
            {
                "id": "action-1",
                "type": "actionNode",
                "position": {"x": 450, "y": 175},
                "data": {
                    "label": "Generate Blog Post",
                    "prompt": "Write a comprehensive, engaging blog post about: {topic}\n\nTarget audience: {audience}\n\nRequirements:\n- Create an attention-grabbing headline\n- Write an engaging introduction\n- Use clear headings and subheadings\n- Include practical examples or tips\n- Add a compelling conclusion with call-to-action\n- Make it SEO-friendly\n- Keep it informative and valuable\n- Length: 800-1200 words",
                    "model": "mistral-small-latest",
                    "temperature": 0.7,
                    "title": "Blog Post Generator"
                }
            },
            {
                "id": "output-1",
                "type": "outputNode",
                "position": {"x": 800, "y": 175},
                "data": {
                    "label": "Blog Post",
                    "fileType": "markdown",
                    "title": "Complete Blog Post",
                    "description": "SEO-optimized blog post ready for publishing"
                }
            }
        ],
        "edges": [
            {"id": "e1-3", "source": "input-1", "target": "action-1", "animated": True},
            {"id": "e2-3", "source": "input-2", "target": "action-1", "animated": True},
            {"id": "e3-4", "source": "action-1", "target": "output-1", "animated": True}
        ],
        "createdAt": datetime.utcnow(),
        "userId": "system", 
        "isPublic": True,
        "tags": ["blog", "content", "writing", "seo", "marketing"]
    },
    
    {
        "_id": ObjectId(),
        "name": "📊 Data Analyzer",
        "description": "Analyzes data and provides insights with recommendations",
        "category": "analysis",
        "coverImage": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=400",
        "nodes": [
            {
                "id": "input-1",
                "type": "inputNode",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "Data Description",
                    "variable": "data_description", 
                    "inputType": "textarea",
                    "placeholder": "Describe your data or paste data samples",
                    "description": "What data do you want to analyze?"
                }
            },
            {
                "id": "input-2",
                "type": "inputNode",
                "position": {"x": 100, "y": 250},
                "data": {
                    "label": "Analysis Goals",
                    "variable": "goals",
                    "inputType": "textarea",
                    "placeholder": "What insights are you looking for?",
                    "description": "What questions should the analysis answer?"
                }
            },
            {
                "id": "action-1",
                "type": "actionNode",
                "position": {"x": 450, "y": 175},
                "data": {
                    "label": "Analyze Data",
                    "prompt": "Analyze the following data and provide insights:\n\nData: {data_description}\n\nAnalysis Goals: {goals}\n\nPlease provide:\n1. Key findings and patterns\n2. Statistical insights (if applicable)\n3. Trends and correlations\n4. Actionable recommendations\n5. Potential risks or opportunities\n6. Next steps for further analysis\n\nMake the analysis clear, data-driven, and actionable.",
                    "model": "mistral-small-latest",
                    "temperature": 0.4,
                    "title": "Data Analysis Engine"
                }
            },
            {
                "id": "output-1",
                "type": "outputNode",
                "position": {"x": 800, "y": 175},
                "data": {
                    "label": "Analysis Report",
                    "fileType": "markdown",
                    "title": "Data Analysis Report", 
                    "description": "Comprehensive analysis with insights and recommendations"
                }
            }
        ],
        "edges": [
            {"id": "e1-3", "source": "input-1", "target": "action-1", "animated": True},
            {"id": "e2-3", "source": "input-2", "target": "action-1", "animated": True},
            {"id": "e3-4", "source": "action-1", "target": "output-1", "animated": True}
        ],
        "createdAt": datetime.utcnow(),
        "userId": "system",
        "isPublic": True,
        "tags": ["data", "analysis", "insights", "business", "statistics"]
    },
    
    {
        "_id": ObjectId(),
        "name": "📚 Study Assistant",
        "description": "Creates study materials, summaries, and explanations for any topic",
        "category": "education",
        "coverImage": "https://images.unsplash.com/photo-1481627834876-b7833e8f5570?w=400",
        "nodes": [
            {
                "id": "input-1",
                "type": "inputNode",
                "position": {"x": 100, "y": 100},
                "data": {
                    "label": "Study Topic",
                    "variable": "topic",
                    "inputType": "text",
                    "placeholder": "Enter the subject or topic to study",
                    "description": "What do you want to learn about?"
                }
            },
            {
                "id": "input-2", 
                "type": "inputNode",
                "position": {"x": 100, "y": 250},
                "data": {
                    "label": "Learning Level",
                    "variable": "level",
                    "inputType": "select",
                    "options": ["beginner", "intermediate", "advanced"],
                    "placeholder": "Select your current level",
                    "description": "What's your current understanding level?"
                }
            },
            {
                "id": "action-1",
                "type": "actionNode", 
                "position": {"x": 450, "y": 175},
                "data": {
                    "label": "Create Study Material",
                    "prompt": "Create comprehensive study materials for: {topic}\n\nLearning level: {level}\n\nPlease provide:\n1. Clear explanation of key concepts\n2. Important definitions and terminology\n3. Real-world examples and applications\n4. Step-by-step breakdown of complex ideas\n5. Practice questions or exercises\n6. Memory aids or mnemonics\n7. Additional resources for deeper learning\n\nMake it engaging, well-structured, and appropriate for the {level} level.",
                    "model": "mistral-small-latest",
                    "temperature": 0.5,
                    "title": "Study Material Generator"
                }
            },
            {
                "id": "output-1",
                "type": "outputNode",
                "position": {"x": 800, "y": 175},
                "data": {
                    "label": "Study Guide",
                    "fileType": "markdown",
                    "title": "Complete Study Guide",
                    "description": "Comprehensive study materials with examples and exercises"
                }
            }
        ],
        "edges": [
            {"id": "e1-3", "source": "input-1", "target": "action-1", "animated": True},
            {"id": "e2-3", "source": "input-2", "target": "action-1", "animated": True}, 
            {"id": "e3-4", "source": "action-1", "target": "output-1", "animated": True}
        ],
        "createdAt": datetime.utcnow(),
        "userId": "system",
        "isPublic": True,
        "tags": ["education", "study", "learning", "teaching", "academic"]
    }
]

def seed_example_agents(workflows_collection):
    """Seed the database with example agent workflows"""
    try:
        # Check if examples already exist
        existing = workflows_collection.find_one({"userId": "system"})
        if existing:
            print("Example agents already exist, skipping seed...")
            return
        
        # Insert example agents
        result = workflows_collection.insert_many(EXAMPLE_AGENTS)
        print(f"✅ Seeded {len(result.inserted_ids)} example agents successfully!")
        
        # Print agent names for reference
        for agent in EXAMPLE_AGENTS:
            print(f"  - {agent['name']}: {agent['description']}")
            
    except Exception as e:
        print(f"❌ Failed to seed example agents: {str(e)}")

if __name__ == "__main__":
    print("Example AI Agent Workflows")
    print("=" * 40)
    for agent in EXAMPLE_AGENTS:
        print(f"\n🤖 {agent['name']}")
        print(f"   📝 {agent['description']}")
        print(f"   🏷️  Tags: {', '.join(agent['tags'])}")
        print(f"   🔗 Nodes: {len(agent['nodes'])} | Edges: {len(agent['edges'])}")
