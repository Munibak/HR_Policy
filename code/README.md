# 🤖 SmartHR Assistant

> A Privacy-First Agentic Multimodal RAG System for Enterprise HR Automation

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-v0.1.0-green.svg)](https://www.langchain.com/)

## 📋 Overview

SmartHR Assistant is an enterprise-grade AI system that automates HR policy queries and task execution using **fully local** Large Language Models. Unlike cloud-based solutions, our system ensures complete data sovereignty by running entirely on-premises.

### Key Features

🔒 **Privacy-First**: 100% local deployment, no data leaves your infrastructure  
🧠 **Agentic AI**: Autonomous reasoning and action execution using LangGraph  
👁️ **Multimodal**: Understands text AND images (charts, diagrams) in HR documents  
⚡ **Resource-Efficient**: Runs on consumer hardware with as little as 800MB RAM  
🛠️ **Tool Integration**: Automated leave applications, balance checks, policy search  
🐳 **Docker Ready**: One-command deployment with docker-compose

## 🎯 Research Contributions

This project accompanies our research paper:

> **"SmartHR Assistant: A Comparative Analysis of Agentic Multimodal RAG Models for Enterprise HR Automation"**

**Key Findings:**
- Llama 3.2 (1B) achieves **85% task success** with only **800MB RAM**
- Comparable accuracy to cloud services (GPT-4: 94%) while maintaining privacy
- Multimodal RAG improves coverage by **30%** for visual HR content
- Comprehensive ablation study on model size, temperature, and retrieval strategies

## 🏗️ Architecture

```
User Interface (Streamlit)
          ↓
LangGraph Agentic Layer (ReAct)
          ↓
┌─────────────────────────────────┐
│  Tool Execution Layer:          │
│  • Policy Search (ChromaDB RAG) │
│  • Leave Calculator             │
│  • Balance Check (SQL)          │
│  • Leave Application            │
└─────────────────────────────────┘
          ↓
Data Layer (ChromaDB + SQLite)
          ↓
Model Layer (Llama 3.2 via Ollama + LlaVA)
```

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/I221049/smartHR-assistant.git
cd smartHR-assistant

# Start with docker-compose
docker-compose up
```

Access at `http://localhost:8501`

### Option 2: Local Setup

```bash
# Install dependencies
pip install -r requirements_free.txt

# Run application
streamlit run app_free.py
```

## 📊 Performance Comparison

| Model | Parameters | RAM Usage | Success Rate | Latency | Privacy |
|-------|-----------|-----------|--------------|---------|---------|
| Llama 3.2 (1B) | 1.23B | 800 MB | 85% | 0.8s | ✅ Local |
| Llama 3.2 (3B) | 3.21B | 2.3 GB | 92% | 1.1s | ✅ Local |
| Mistral (7B) | 7.24B | 4.1 GB | 96% | 1.2s | ✅ Local |
| GPT-4 + RAG | - | N/A | 94% | 1.5s | ❌ Cloud |
| Claude 3 Opus | - | N/A | 93% | 1.8s | ❌ Cloud |

**Conclusion:** SmartHR (1B) provides optimal balance for resource-constrained, privacy-critical deployments.

## 🔧 Technology Stack

**Core AI:**
- 🦙 [Llama 3.2](https://github.com/meta-llama/llama-models) - Local LLM inference
- 🔗 [LangChain](https://github.com/langchain-ai/langchain) - RAG orchestration
- 🕸️ [LangGraph](https://github.com/langchain-ai/langgraph) - Agentic workflows
- 🦜 [Ollama](https://ollama.com/) - Model serving
- 👁️ [LlaVA](https://llava-vl.github.io/) - Multimodal understanding

**Infrastructure:**
- 💾 [ChromaDB](https://www.trychroma.com/) - Vector database
- 🗄️ SQLite - Transactional data
- 🎨 [Streamlit](https://streamlit.io/) - User interface
- 🐳 Docker - Containerization

## 📁 Project Structure

```
smarthr-assistant/
├── backend/
│   ├── agent_engine.py       # LangGraph agentic workflows
│   ├── agent_tools.py        # Tool implementations
│   ├── rag_engine.py         # RAG pipeline
│   ├── vector_store.py       # ChromaDB interface
│   └── database.py           # SQLite operations
├── data/
│   ├── uploads/              # HR policy documents
│   └── chroma_db/            # Vector embeddings
├── app_free.py               # Main Streamlit application
├── requirements_free.txt     # Python dependencies
├── docker-compose.yml        # Docker orchestration
├── Dockerfile               # Container definition
└── research_paper.tex       # Academic paper (LaTeX)
```

## 🧪 Evaluation Metrics

Our system was evaluated on 50 HR queries across 5 categories:

| Category | Count | Success Rate (1B) | Success Rate (7B) |
|----------|-------|-------------------|-------------------|
| Policy Questions | 15 | 87% | 97% |
| Leave Calculations | 10 | 90% | 100% |
| Balance Checks | 10 | 100% | 100% |
| Leave Applications | 10 | 80% | 95% |
| Multi-Step Queries | 5 | 60% | 80% |
| **Overall** | **50** | **85%** | **96%** |

## 🔬 Research Paper

This implementation accompanies our academic research on local-first agentic AI for enterprise applications.

**Paper:** [research_paper.pdf](./research_paper.pdf)  
**LaTeX Source:** [research_paper.tex](./research_paper.tex)

**Citation:**
```bibtex
@inproceedings{zainab2025smarthr,
  title={SmartHR Assistant: A Comparative Analysis of Agentic Multimodal RAG Models for Enterprise HR Automation},
  author={Zainab, Shayane and Fatima, Zainab and Akhtar, Munib},
  booktitle={Proceedings of [Conference Name]},
  year={2025},
  organization={National University of Computer and Emerging Sciences}
}
```

## 🎓 Academic Context

**Course:** Generative AI  
**Institution:** National University of Computer and Emerging Sciences (FAST-NUCES), Islamabad  
**Instructor:** Dr. Akhtar Jamil

## 🛣️ Roadmap

- [x] Core RAG pipeline with ChromaDB
- [x] Agentic workflows using LangGraph
- [x] Multimodal document processing (LlaVA)
- [x] Leave management tools
- [x] Docker deployment
- [x] Comprehensive ablation studies
- [ ] Multi-language support (Urdu, Arabic)
- [ ] HRIS integration (SAP, Workday)
- [ ] Voice interface
- [ ] Federated learning for privacy-preserving improvements
- [ ] Production-grade authentication

## 📝 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.


## 📧 Contact

**Authors:** Shayane Zainab, Zainab Fatima, Munib Akhtar  
**Institution:** FAST-NUCES Islamabad

---

⭐ **Star this repo if you found it useful!**

🔗 **Related Work:** Check our research paper for detailed technical analysis and comparisons.
