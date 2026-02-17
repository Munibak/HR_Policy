# Start Ollama with F: drive configuration
Write-Host "=== Starting Ollama with F: Drive Storage ===" -ForegroundColor Cyan
# Start Ollama with F: drive configuration
Write-Host "=== Starting Ollama with F: Drive Storage ===" -ForegroundColor Cyan
Write-Host ""

# Set environment variable to use F: drive for models
$env:OLLAMA_MODELS = "F:\Ollama\models"
Write-Host "OLLAMA_MODELS set to: $env:OLLAMA_MODELS" -ForegroundColor Green

# IMPORTANT: Allow Docker containers to connect to Ollama
$env:OLLAMA_HOST = "0.0.0.0:11434"
Write-Host "OLLAMA_HOST set to: $env:OLLAMA_HOST (allows Docker access)" -ForegroundColor Green

# Add Ollama to PATH for this session
$ollamaPath = "C:\Users\$env:USERNAME\AppData\Local\Programs\Ollama"
if ($env:Path -notlike "*$ollamaPath*") {
    $env:Path += ";$ollamaPath"
    Write-Host "Added Ollama to PATH" -ForegroundColor Green
}

Write-Host ""
Write-Host "=== Starting Ollama Server ===" -ForegroundColor Cyan
Write-Host "Models will be stored in: F:\Ollama\models" -ForegroundColor Yellow
Write-Host "Listening on: 0.0.0.0:11434 (accessible from Docker)" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Start Ollama server
& ollama serve
