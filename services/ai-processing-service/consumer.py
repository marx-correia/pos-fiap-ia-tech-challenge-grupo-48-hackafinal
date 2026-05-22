import aio_pika
import asyncio
import json
import logging
from pathlib import Path

from PIL import Image
import pytesseract
import ollama


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)


BASE = Path("/storage/reports")
BASE.mkdir(exist_ok=True)


PROMPT = '''
Você é um arquiteto de software especialista.

Analise diagramas arquiteturais.

Retorne SOMENTE JSON válido.

Formato obrigatório:

{
  "summary": "",
  "components": [],
  "integrations": [],
  "risks": [],
  "recommendations": []
}

Regras:
- NÃO use markdown
- NÃO use crases
- NÃO escreva texto fora do JSON
- NÃO explique nada
'''


async def get_rabbitmq_connection():

    connection = None

    while connection is None:

        try:

            logging.info("Tentando conectar RabbitMQ...")

            connection = await aio_pika.connect_robust(
                "amqp://guest:guest@rabbitmq/"
            )

            logging.info("RabbitMQ conectado!")

        except Exception as e:

            logging.error(f"Erro RabbitMQ: {e}")

            await asyncio.sleep(5)

    return connection


async def get_ollama_client():

    client = None

    while client is None:

        try:

            logging.info("Tentando conectar Ollama...")

            client = ollama.Client(
                host="http://ollama:11434"
            )

            client.list()

            logging.info("Ollama conectado!")

        except Exception as e:

            logging.error(f"Erro Ollama: {e}")

            await asyncio.sleep(10)

    return client


async def ensure_models(client):

    required_models = [
        "llava",
        "llama3.2"
    ]

    try:

        models_response = client.list()

        model_names = []

        if hasattr(models_response, "models"):

            model_names = [
                m.model
                for m in models_response.models
            ]

        logging.info(f"Modelos disponíveis: {model_names}")

        for model in required_models:

            if model not in str(model_names):

                logging.info(f"Modelo {model} não encontrado.")

                logging.info(f"Baixando modelo {model}...")

                client.pull(model)

                logging.info(f"Modelo {model} instalado!")

    except Exception as e:

        logging.error(f"Erro verificando modelos: {e}")


async def analyze_image_with_llava(
    client,
    file_path,
    extracted_text
):

    logging.info("Executando análise visual com LLaVA...")

    response = client.chat(
        model="llava",
        messages=[
            {
                "role": "user",
                "content": f'''
Analise esta imagem arquitetural.

Texto OCR extraído:

{extracted_text}

Descreva:
- componentes
- fluxos
- integrações
- tecnologias aparentes
- possíveis riscos arquiteturais
''',
                "images": [file_path]
            }
        ]
    )

    return response["message"]["content"]


async def generate_structured_json(
    client,
    vision_content,
    extracted_text
):

    logging.info("Gerando JSON estruturado...")

    final_prompt = f'''
{PROMPT}

Descrição visual identificada:

{vision_content}

Texto OCR:

{extracted_text}

IMPORTANTE:
- Responda APENAS JSON válido
- Não escreva explicações
- Não use markdown
- Não use crases
'''

    response = client.chat(
        model="llama3.2",
        messages=[
            {
                "role": "user",
                "content": final_prompt
            }
        ]
    )

    return response["message"]["content"]


def validate_json(raw_content):

    try:

        parsed_json = json.loads(raw_content)

        logging.info("JSON validado com sucesso.")

        return parsed_json

    except Exception as e:

        logging.error(f"Erro validando JSON: {e}")

        return {
            "status": "ERRO",
            "raw_response": raw_content
        }


async def process_message(message):

    async with message.process():

        try:

            body = json.loads(message.body.decode())

            analysis_id = body["analysis_id"]

            file_path = body["file_path"]

            logging.info(
                f"Processando análise: {analysis_id}"
            )

            image = Image.open(file_path)

            logging.info("Executando OCR...")

            extracted_text = pytesseract.image_to_string(
                image
            )

            logging.info(
                f"Texto OCR extraído: {extracted_text[:300]}"
            )

            client = await get_ollama_client()

            await ensure_models(client)

            vision_content = await analyze_image_with_llava(
                client,
                file_path,
                extracted_text
            )

            logging.info(
                f"Descrição visual: {vision_content[:500]}"
            )

            raw_json = await generate_structured_json(
                client,
                vision_content,
                extracted_text
            )

            parsed_json = validate_json(raw_json)

            report_path = BASE / f"{analysis_id}.json"

            with open(report_path, "w") as f:

                json.dump(
                    parsed_json,
                    f,
                    indent=2,
                    ensure_ascii=False
                )

            logging.info(
                f"Relatório salvo: {report_path}"
            )

        except Exception as e:

            logging.exception(
                f"Erro processando mensagem: {e}"
            )


async def main():

    connection = await get_rabbitmq_connection()

    channel = await connection.channel()

    queue = await channel.declare_queue(
        "analysis_queue",
        durable=True
    )

    await queue.consume(process_message)

    logging.info("Aguardando mensagens...")

    await asyncio.Future()


try:

    asyncio.run(main())

except Exception as e:

    logging.exception(e)