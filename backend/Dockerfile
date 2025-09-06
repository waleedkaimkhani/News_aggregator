# ---- Base Stage ----
# Use a specific Python version for reproducibility
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*


# ---- Builder Stage ----
# This stage installs all Python dependencies
FROM base as builder

# Install build tools
RUN pip install --upgrade pip

# Copy only the requirements files
COPY backend/requirements.txt backend/requirements-dev.txt ./

# Install production dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install development dependencies (if needed for testing in CI/CD)
RUN pip install --no-cache-dir -r requirements-dev.txt


# ---- Final Stage ----
# This is the final, lean image for production
FROM base as final

# Copy installed packages from the builder stage
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy the application code
COPY backend /app/backend

# Expose API port
EXPOSE 8000

# Start FastAPI server with Uvicorn
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
