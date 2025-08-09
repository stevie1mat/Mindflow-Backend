# Mindflow Builder Backend API

FastAPI backend service for the Mindflow Builder application, providing AI-powered natural language processing for workflow generation using Mistral AI and TMFlow DSL.

## Features

- **Natural Language Processing**: Convert natural language descriptions into structured workflows
- **TMFlow DSL Generation**: Generate domain-specific language code for workflow automation
- **Intent Classification**: Automatically detect workflow types (blog writing, translation, coding, etc.)
- **Entity Extraction**: Identify inputs, outputs, topics, and languages from user requests
- **Fallback Processing**: Works with or without Mistral AI API key using local pattern matching
- **CORS Support**: Configured for frontend integration
- **Validation**: DSL syntax validation and workflow type checking

## Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or navigate to the backend directory**
   ```bash
   cd mindflow-backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp env.example .env
   # Edit .env file with your configuration
   ```

4. **Start the server**
   ```bash
   python start_server.py
   ```

The API will be available at `http://localhost:8000`

## API Endpoints

### Core Endpoints

#### `POST /api/mistral-api`
Main endpoint for natural language processing and workflow generation.

**Request Body:**
```json
{
  "message": "Create a blog post about sustainable energy"
}
```

**Response:**
```json
{
  "dsl": "WORKFLOW blog_writing { ... }",
  "steps": [
    {
      "id": 1,
      "command": "INPUT",
      "description": "Collect blog topic and requirements",
      "args": ["topic", "audience", "tone"]
    }
  ],
  "intent": {
    "type": "blog_writing",
    "entities": {
      "inputs": ["topic", "audience", "tone"],
      "outputs": ["blog_content", "html_file"],
      "topics": ["sustainable energy"],
      "languages": []
    }
  },
  "confidence": 0.85,
  "message": "Generated blog writing workflow with 4 steps"
}
```

#### `GET /health`
Health check endpoint for monitoring service status.

#### `GET /api/workflow-types`
Get available workflow types and their descriptions.

#### `POST /api/validate-dsl`
Validate DSL syntax and structure.

## Workflow Types

The API supports automatic detection and generation of these workflow types:

- **Blog Writing**: SEO-optimized content creation
- **Translation**: Multi-language text translation
- **Python Coding**: Code generation with tests and documentation
- **Data Processing**: Analysis and visualization workflows
- **Email Automation**: Automated email campaigns
- **General**: Custom workflows for any automation task

## Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `MISTRAL_API_KEY` | Mistral AI API key for enhanced processing | None | No* |
| `HOST` | Server host address | 0.0.0.0 | No |
| `PORT` | Server port number | 8000 | No |
| `DEBUG` | Enable debug mode | true | No |
| `CORS_ORIGINS` | Allowed CORS origins (comma-separated) | localhost origins | No |

*The API works with fallback processing if Mistral API key is not provided.

### Mistral AI Integration

To enable enhanced AI processing:

1. Sign up for a Mistral AI account at https://console.mistral.ai/
2. Generate an API key
3. Add it to your `.env` file:
   ```
   MISTRAL_API_KEY=your_api_key_here
   ```

Without the API key, the service uses local pattern matching for workflow generation.

## Development

### Project Structure

```
mindflow-backend/
├── mindflow_api.py          # Main FastAPI application
├── start_server.py          # Server startup script
├── requirements.txt         # Python dependencies
├── env.example             # Environment configuration template
├── README.md               # This file
└── (copied files from TradeMinutesAgenticAI)
```

### Running in Development Mode

```bash
# Install dependencies
pip install -r requirements.txt

# Start with auto-reload
python start_server.py
```

### API Testing

Test the main endpoint:

```bash
curl -X POST "http://localhost:8000/api/mistral-api" \
  -H "Content-Type: application/json" \
  -d '{"message": "Create a Python function to sort a list"}'
```

## Frontend Integration

Update your frontend's Mistral service to use the new endpoint:

```typescript
// In mistralService.ts
const apiUrl = 'http://localhost:8000/api/mistral-api'  // Updated endpoint

// Send request
const response = await axios.post(apiUrl, { message: prompt })
```

## Deployment

### Production Deployment

1. **Set production environment variables**
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Start with production server**: `uvicorn mindflow_api:app --host 0.0.0.0 --port 8000`

### Docker Deployment (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "mindflow_api:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test the API endpoints
5. Submit a pull request

## License

This project is part of the Mindflow Builder application suite.

## Support

For issues and support:
- Check the API health endpoint: `/health`
- Review server logs for debugging
- Ensure environment variables are properly configured
- Verify Mistral AI API key if using enhanced processing
