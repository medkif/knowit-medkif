FROM python:3.11

WORKDIR /app

# Create the data folder in docker
RUN mkdir -p /app/data

# install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ .

# Run
CMD ["python", "main.py"]