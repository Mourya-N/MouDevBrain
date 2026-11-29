## 🧠 MouCodeBrain — AI-Powered Codebase Intelligence

**MouCodeBrain** is a high-performance, full-stack intelligence platform that allows developers to interact with their entire codebase using natural language. Built with a modern microservices architecture, it leverages Large Language Models (LLMs) and Vector Search to provide deep insights into complex projects.

---

## ✨ Core Features

- 💬 **Codebase Chat**: Context-aware natural language interface to ask questions about logic, patterns, and documentation.
- 🏗️ **Architecture Visualization**: Automatically generate interactive system architecture and dependency graphs.
- 🛡️ **AI Guard**: Proactive analysis for bugs, security vulnerabilities (`Snyk`/`OWASP` patterns), and code smells.
- 📊 **Insight Dashboard**: Real-time statistics on language distribution, framework usage, and repository health.

---

## 🛠️ Technology Stack

| Component | Technology |
| :--- | :--- |
| **Frontend** | React 18, Tailwind CSS, Vite, React Flow |
| **Backend** | Spring Boot 3 (Java 17), Spring Security, JWT, MongoDB |
| **AI Engine** | Python 3.11, FastAPI, LangChain, Groq (`ChatGroq`), HuggingFace Embeddings (`all-MiniLM-L6-v2`), FAISS Vector DB |
| **Tooling** | Docker, Docker Compose, Maven |

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Groq API Key ([console.groq.com/keys](https://console.groq.com/keys)) *(optional — runs in Demo Mode if omitted)*
- Node.js & npm *(only needed if running the frontend locally outside Docker)*

### Deployment (All Services with Docker)
1. **Clone & Enter**:
   ```bash
   git clone https://github.com/mouuuryan/MouCodeBrain.git
   cd MouDevBrain
   ```

2. **Configure Environment**:
   Create `ai-engine/.env` with your Groq credentials:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   # Optional: override the default model (openai/gpt-oss-120b)
   # GROQ_MODEL=openai/gpt-oss-120b
   ```

3. **Launch with Docker**:
   ```bash
   docker compose up -d --build
   ```

4. **Access the Services**:
   - **Frontend:** `http://localhost:3000`
   - **Backend API:** `http://localhost:8080`
   - **AI Engine:** `http://localhost:8000`
   - **MongoDB:** `localhost:27017`

### Optional: Run Frontend Locally (with Backend & AI Engine in Docker)
```bash
docker compose up -d mongodb backend ai-engine
cd frontend
npm install
npm run dev
```
The frontend will be available at `http://localhost:3000`.

---

## 🤝 Contributing

We welcome contributions! Please feel free to submit a Pull Request or open an issue for any bugs or feature requests.

---

*Developed with love by [mouuuryan](https://github.com/moouuuurya)*
