# TradeMinutesAgenticAI Deployment Guide

## Issue Resolution

The main issue is a dependency conflict between `pydantic` versions. Here are the solutions:

### Solution 1: Use Updated Requirements (Recommended)
Use the updated `requirements.txt` with compatible versions:
```bash
pip install -r requirements.txt
```

### Solution 2: Use Minimal Requirements
If you encounter Rust compilation issues, use the minimal requirements:
```bash
pip install -r requirements-minimal.txt
```

### Solution 3: Use No-Rust Alternative
For environments with Rust compilation issues:
```bash
pip install -r requirements-no-rust.txt
```

## Environment Variables

Create a `.env` file with the following variables:
```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=MyClusterDB
OPENAI_API_KEY=your_openai_api_key
MISTRAL_API_KEY=your_mistral_api_key
```

## Docker Deployment

### Option 1: Use Multi-stage Build
```dockerfile
# Build stage
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Runtime stage
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
EXPOSE 8000
CMD ["uvicorn", "agentic_task_matcher:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Option 2: Use Alpine Linux (Smaller Image)
```dockerfile
FROM python:3.11-alpine
WORKDIR /app
RUN apk add --no-cache gcc musl-dev
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "agentic_task_matcher:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Render.com Deployment

For Render.com deployment, use these settings:

### Build Command:
```bash
pip install -r requirements.txt
```

### Start Command:
```bash
uvicorn agentic_task_matcher:app --host 0.0.0.0 --port $PORT
```

### Environment Variables:
- `MONGODB_URI`: Your MongoDB connection string
- `MONGODB_DB`: Database name
- `OPENAI_API_KEY`: Your OpenAI API key
- `MISTRAL_API_KEY`: Your Mistral API key

## Troubleshooting

### Rust Compilation Issues
If you encounter Rust compilation errors:
1. Use `requirements-minimal.txt` instead
2. Ensure you have build tools installed
3. Consider using pre-compiled wheels

### Dependency Conflicts
If you get dependency conflicts:
1. Use the updated `requirements.txt` with compatible versions
2. Consider using `requirements-no-rust.txt` for simpler deployment
3. Update your Python version to 3.11+

### Memory Issues
If you encounter memory issues during build:
1. Use Alpine Linux base image
2. Use multi-stage builds
3. Increase build memory allocation in your deployment platform

## Health Check

The application includes a health check endpoint:
```
GET /ping
```

Expected response: `pong`

## API Endpoints

- `POST /api/workflows` - Save workflow
- `PUT /api/workflows/{workflow_id}` - Update workflow
- `DELETE /api/workflows/{workflow_id}` - Delete workflow
- `GET /api/workflows` - List workflows
- `GET /api/workflows/{workflow_id}` - Get workflow by ID
- `POST /api/workflow-chat/{workflow_id}` - Chat with workflow
- `GET /api/workflow-chat-history/{workflow_id}` - Get chat history
- `DELETE /api/workflow-chat-history/{workflow_id}` - Delete chat history
- `POST /api/agentic-chat` - Agentic chat endpoint 