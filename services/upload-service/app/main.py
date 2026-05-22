from fastapi import FastAPI, UploadFile, File
from pathlib import Path
import aio_pika
import json
import uuid

app = FastAPI(title="FIAP Secure Systems - Upload Service")

BASE = Path("/storage/diagrams")
BASE.mkdir(exist_ok=True)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/api/v1/analysis")
async def upload(file: UploadFile = File(...)):

    analysis_id = str(uuid.uuid4())

    file_path = BASE / f"{analysis_id}_{file.filename}"

    content = await file.read()

    with open(file_path, "wb") as f:
        f.write(content)

    payload = {
        "analysis_id": analysis_id,
        "file_path": str(file_path)
    }

    connection = await aio_pika.connect_robust(
        "amqp://guest:guest@rabbitmq/"
    )

    async with connection:

        channel = await connection.channel()

        queue = await channel.declare_queue(
            "analysis_queue",
            durable=True
        )

        await channel.default_exchange.publish(
            aio_pika.Message(
                body=json.dumps(payload).encode()
            ),
            routing_key=queue.name
        )

    return {
        "analysis_id": analysis_id,
        "status": "RECEBIDO"
    }
