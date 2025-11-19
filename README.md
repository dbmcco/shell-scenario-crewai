# Shell Scenario Planning - CrewAI Service

Multi-agent AI service powering strategic foresight conversations using Shell's scenario planning methodology.

## Overview

This FastAPI service orchestrates conversations between AI agents to facilitate scenario planning workshops:

- **Dr. Michelle Wells**: Moderator trained in Shell methodology
- **Six Specialists**: Economist, Ecologist, Futurist, Geopolitician, Anthropologist, Contrarian

## Endpoints

- `POST /jobs` - Create new chat/consultation job
- `GET /jobs/{job_id}` - Poll job status and results
- `GET /health` - Health check

## Environment Variables

```bash
OPENAI_API_KEY=your_openai_key    # Required for GPT-4
# OR
ANTHROPIC_API_KEY=your_anthropic_key  # Required for Claude
```

## Deployment

### Railway

This service is designed for Railway deployment:

```bash
railway link
railway up
railway variables set OPENAI_API_KEY=your_key
```

### Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Integration

This service is consumed by the [shell-scenario-web](https://github.com/dbmcco/shell-scenario-web) Next.js frontend.
