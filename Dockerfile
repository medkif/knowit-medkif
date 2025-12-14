FROM python:3.11

# Install cron on container
RUN apt-get update && apt-get install -y cron && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Create the data folder in docker
RUN mkdir -p /app/data

# install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ .
COPY start-etl-cron.sh .

RUN chmod +x start-etl-cron.sh 

ENTRYPOINT ["/app/start-etl-cron.sh"]

# # Run
# CMD ["python", "main.py"]