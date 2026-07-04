# Use a lightweight Python base image
FROM python:3.11-slim

# Set environment variables to prevent Python from writing pyc files and buffering stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory in the container
WORKDIR /app

# Copy requirements file first to take advantage of Docker cache layering
COPY requirements.txt /app/

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application files
COPY . /app/

# Expose output folder as a volume for easy retrieval of generated reports
VOLUME [ "/app/outputs" ]

# Set entry point to main.py
ENTRYPOINT ["python", "main.py"]
