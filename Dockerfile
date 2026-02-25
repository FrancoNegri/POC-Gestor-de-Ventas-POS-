# Use official Python image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y 
    build-essential 
    curl 
    software-properties-common 
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Expose Streamlit port
EXPOSE 8084

# Run streamlit
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8084", "--server.address=0.0.0.0", "--browser.gatherUsageStats=false"]
