# vanguard.ai 🚀

**vanguard.ai** is an ultra-fast, high-performance Technical Watch platform designed to automatically monitor emerging open-source AI projects (GitHub) and cutting-edge algorithms (ArXiv).

Built with an offline-first private AI mindset, the architecture uses a Local Llama-3 model to independently score and summarize research papers and extract recommended *"Good First Issues"* directly from GitHub repositories.

![vanguard.ai Platform Demo](./assets/demo.webp)

---

## 🎯 Core Features

- **GitHub Radar**: High-density interactive data grid parsing stargazers, forks, stack languages, growth velocity, and actively open issues for specified AI accounts.
- **ArXiv Atelier**: A dynamic gallery mapping complex academic XML feeds. It automatically reads abstracts and scores them using local Meta Llama-3 models natively patched with Pydantic JSON structures.
- **Favorites Persistence**: Easily save repositories or algorithms offline with Tanstack local-state caching.

## 🛠️ Technology Stack

### Backend
- **Python 3.11+ / FastAPI**: Ultra-lightweight asynchronous REST gateway.
- **Polars (Rust-based Pandas alternative)**: High-speed LazyFrames extracting directly from Parquet chunk files to drastically optimize RAM requirements.
- **Ollama / Llama-3 / Instructor**: Strict Pydantic-JSON model evaluation running fully locally over MacOS Metal architecture.

### Frontend
- **React + Next.js 16 (App Router)**: Lightning-fast Server/Client hybrid hydration and CSS variables.
- **Tailwind CSS v4 (Glassmorphism theme)**: A meticulously deep-slate space UI paired with highly refined grids and fluid micro-transitions.
- **TanStack Query / Table**: Robust handling of loading UI skeletons, automatic background refetching, and responsive dynamic column formatting.

---

## 🏎️ Getting Started

### 1. The Data Ingestion Engine (Backend)

Ensure you have [Ollama](https://ollama.com/) loaded with `llama3`.

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the ingestion worker (Will pull live Github/ArXiv API & evaluate with local LLM)
python worker.py

# Launch the FastAPI Server
uvicorn main:app --reload
```

### 2. The Next.js Interface (Frontend)

Open a new terminal to start the UI.

```bash
cd frontend
npm install
npm run dev
```

Navigate to `http://localhost:3000` to dive into your personalized AI watch radar!
