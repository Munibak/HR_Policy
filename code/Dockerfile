# Use Python slim image - fastest option
FROM python:3.11-slim

WORKDIR /app

# Copy and install requirements first (Docker will cache this layer)
COPY requirements_free.txt .
RUN pip install --no-cache-dir -r requirements_free.txt

# Pre-download the embedding model to avoid runtime download issues
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

# Copy the rest of the application
COPY . .

# Create data directories
RUN mkdir -p /app/data/uploads /app/data/chroma_db

# Expose port
EXPOSE 8501

# Run app
CMD ["streamlit", "run", "app_free.py", "--server.port=8501", "--server.address=0.0.0.0"]
