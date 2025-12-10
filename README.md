# Performa - AI Project Builder

Performa is an advanced AI-powered application designed to generate complete, modular project structures and code based on user requirements. It features a modern React frontend and a robust FastAPI backend, leveraging Large Language Models (LLMs) to act as a virtual development team.

## Features

- **AI-Driven Code Generation**: Generates full-stack project structures (folders and files) from natural language prompts.
- **Modular Backend Architecture**: Built with FastAPI, following a clean, scalable structure (API, Core, Services, Schemas).
- **Interactive Frontend**: A VS Code-like interface built with React, featuring a chat interface and file explorer.
- **Live Project Preview**: View the generated file structure and code directly within the application.
- **Session Management**: Keeps track of user sessions and generated projects.

## Tech Stack

- **Frontend**: React, Vite, Tailwind CSS, Lucide React
- **Backend**: Python, FastAPI, Uvicorn
- **AI Integration**: OpenAI API / Groq API (configurable)

## Directory Structure

```
performa/
├── backend/            # FastAPI Backend
│   ├── app/            # Application Logic
│   │   ├── api/        # API Endpoints
│   │   ├── core/       # Configuration
│   │   ├── services/   # Business Logic (LLM)
│   │   └── ...
│   └── main.py         # Entry Point
├── frontend/           # React Frontend
│   ├── src/
│   └── ...
└── ...
```
