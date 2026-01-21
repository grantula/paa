FROM python:3.12-slim

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create directories for data and downloads
RUN mkdir -p qobuz_dl

# Set environment variables (can be overridden)
ENV PYTHONUNBUFFERED=1

# Run the main application
CMD ["python", "main.py"]
