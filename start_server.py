#!/usr/bin/env python3
"""
Mindflow Builder API Server
Simple startup script for the Mindflow Builder backend API
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """Start the Mindflow Builder API server"""
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    print("🚀 Starting Mindflow Builder API Server...")
    print(f"📡 Server will run on: http://{host}:{port}")
    print("🔗 Main endpoint: /api/mistral-api")
    print("❤️  Health check: /health")
    print("📚 Workflow types: /api/workflow-types")
    
    # Check if Mistral API key is set
    mistral_key = os.getenv("MISTRAL_API_KEY")
    if mistral_key:
        print("✅ Mistral AI API key is configured")
    else:
        print("⚠️  Mistral AI API key not found - using fallback parser")
        print("   Set MISTRAL_API_KEY environment variable for enhanced AI processing")
    
    print("\n" + "="*60)
    
    # Start the server
    uvicorn.run(
        "mindflow_api:app",
        host=host,
        port=port,
        reload=True,  # Enable auto-reload during development
        access_log=True
    )

if __name__ == "__main__":
    main()
