
# 🤖 Intelligent Customer Support Automation System

An AI-powered e-commerce customer support application built using
LangChain, LangGraph, RAG, FastAPI, Streamlit, PostgreSQL and Ollama.

## 🚀 Project Overview

This project automates common e-commerce customer support operations
using an intelligent AI agent.

Customers can interact with the chatbot to:
- Track orders
- Understand shipping and delivery policies
- Ask about returns and refunds
- Report damaged products
- Request order cancellations
- Create support tickets
- Request human support escalation

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and tools |
| LangGraph | Agent workflow and memory |
| Ollama | Local LLM execution |
| Llama 3.2 3B | Language model |
| ChromaDB | Vector database |
| HuggingFace | Text embeddings |
| PostgreSQL | Customer and order database |
| SQLAlchemy | Database ORM |
| FastAPI | Backend API |
| Streamlit | Frontend dashboard |
| Docker | Containerization |

## 🏗️ Architecture

Customer
   |
   v
Streamlit Frontend
   |
   v
FastAPI Backend
   |
   v
LangGraph AI Agent
   |
   +----------------------+
   |          |           |
   v          v           v
Policy RAG  PostgreSQL  LangChain Tools
   |          |           |
   +----------+-----------+
              |
              v
         Ollama LLM

## 📁 Project Structure

customer-support-agent/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── seed.py
│   ├── agent.py
│   ├── agent_tools.py
│   ├── document_processor.py
│   ├── embedding_generator.py
│   ├── vector_store.py
│   ├── retriever.py
│   └── rag_chain.py
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── data/
│   └── policies/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md

## ⚙️ Installation

### 1. Clone the repository

git clone https://github.com/mohammadimran82/customer-support-agent.git

cd customer-support-agent

### 2. Start Docker Desktop

Make sure Docker Desktop is running.

### 3. Start the application

docker compose up -d --build

### 4. Download the Ollama model

docker compose exec ollama ollama pull llama3.2:3b

### 5. Initialize the database

docker compose exec api python -m app.seed

### 6. Prepare the policy vector database

docker compose exec api python -m app.vector_store

### 7. Access the application

Frontend:
http://localhost:8501

Backend:
http://localhost:8000

API Documentation:
http://localhost:8000/docs

## 🧠 AI Capabilities

- Intent-based customer support
- Tool calling using LangChain
- Agent workflow using LangGraph
- Conversation memory using MemorySaver
- Retrieval-Augmented Generation using ChromaDB
- Local LLM inference using Ollama

## 🗄️ Database

PostgreSQL stores:
- Customer information
- Order information
- Tracking numbers
- Support tickets
- Ticket status and escalation information

## 🐳 Docker Services

The application uses Docker Compose to run:
- FastAPI
- Streamlit
- PostgreSQL
- Ollama

## 🔮 Future Improvements

- Customer authentication
- Role-based admin access
- Email notifications
- Automated order updates
- Advanced agent monitoring
- Production deployment

## 👨‍💻 Author

Mohammad Imran

GitHub:
https://github.com/mohammadimran82
