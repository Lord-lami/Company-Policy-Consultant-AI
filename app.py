import os, socket, logging, json

import faiss

from dotenv import load_dotenv

# Use the cached sentence transformer
# os.environ["HF_HUB_OFFLINE"] = "1"

from sentence_transformers import SentenceTransformer

from google import genai
from google.genai import types
from google.genai.errors import ServerError

from extract_policy_sections import extract_policy
# from huggingface_hub import login

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logging.disable()

load_dotenv()

# login(token=os.getenv("HF_TOKEN"))

# Initialize Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL_NAME = "models/gemini-3.5-flash-lite"


# Initialize local embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# Store document chunks and their metadata
chunks = []
metadata = []
index = None


def process_policy_sections():
    """Extract, chunk and embed PDF content."""

    global index

    sections = extract_policy()

    for s in sections:
        # section_chunks = split_text(s["text"])

        # for chunk in section_chunks:
        chunks.append(s["text"])

        metadata.append({
            "source": s["source"],
            "section": s["section"]
        })

    if not chunks:
        raise ValueError("No extractable text found.")

    # Generate embeddings locally
    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    embeddings = embeddings.astype("float32")

    # Create FAISS index
    index = faiss.IndexFlatIP(
        embeddings.shape[1]
    )

    index.add(embeddings)

    print(f"Processed {len(chunks)} chunks.")


def retrieve_context(question: str, top_k: int = 4) -> list[dict]:
    """Retrieve relevant chunks."""

    # question is put in a list because we want the query_embedding to be a 2D array
    # FAISS needs a 2D array for searching
    query_embedding = embedding_model.encode_query(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    ).astype("float32")

    if index:
        scores, indices = index.search(
            query_embedding,
            min(top_k, len(chunks))
        )
    else:
        return []

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        results.append({
            "text": chunks[idx],
            "source": metadata[idx]["source"],
            "section": metadata[idx]["section"],
            "score": float(score)
        })

    return results


def ask_question(question: str):
    """Generate an answer using retrieved context."""

    results = retrieve_context(question)

    context = "\n\n".join([
        f"Source: {item['source']}, "
        f"Section: {item['section']}\n"
        f"{item['text']}"
        for item in results
    ])

    prompt = f"""
You are a Kestrel Nova Ltd policy assistant. 

Answer the staff's question using only the provided policy context.

Return a JSON object following the provided response schema.

Instructions:

1. Put the question in the question field.
2. Set answered to true if the provided context contains sufficient information to answer the question. Otherwise, set it to false.
3. Put your response in the answer field. If the question cannot be answered from the context, answer "The policy documents do not contain information about this." and return an empty citations array.
4. Populate citations with the policy section(s) that directly support your answer.
5. Each citation must contain:
    doc_id: The ID of the source document.
    section: The section number containing the supporting information.
    quote: An exact quotation from the source text.
6. Do not invent document IDs, section numbers, or quotations.
7. If no relevant supporting information exists, return an empty citations array.
8. Do not include information that is not supported by the provided context.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}
"""
    try:
        schema = {
            "type": "OBJECT",
            "properties": {
                "question": {
                    "type": "STRING"
                },
                "answered": {
                    "type": "BOOLEAN"
                },
                "answer": {
                    "type": "STRING"
                },
                "citations": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "doc_id": {
                                "type": "STRING"
                            },
                            "section": {
                                "type": "STRING"
                            },
                            "quote": {
                                "type": "STRING"
                            }
                        },
                        "required": ["doc_id", "section", "quote"]
                    }
                }
            },
            "required": ["answered", "answer", "citations"]
        }

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema
            )
        )
        if response.text:
            try:
                return json.loads(response.text)
            except json.JSONDecodeError as e:
                return {"error": f"Invalid JSON: {e}"}
        else:
            return {"error": "Empty model response"}
    except ServerError:
        return {"error" : "The model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."}

# TODO: Update README.md
# TODO: Write a report on failures and improvement recommendations
# TODO: Make a demo video demonstrating the app
# TODO: Make a LinkedIn post about the app


def run_api():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    PORT = int(os.getenv("PORT", 8000))
    sock.bind(("127.0.0.3", PORT))
    sock.listen(1)
    sock.settimeout(1.0)
    print("Server Listening on 127.0.0.3:1273")
    try:
        while True:
            try:
                conn, _ = sock.accept()
            except socket.timeout:
                continue
            with conn:
                buff = conn.recv(1024)
                request = buff.decode()

                method, path, _ = request.split(maxsplit=2)
                request_body = request.rsplit("\r\n\r\n", maxsplit=1)[1]

                logging.debug(request)
                logging.debug("Method:", method)
                logging.debug("Path:", path)
                logging.debug("Body:", request_body)

                if path == "/ask":
                    if method == "POST":
                        try:
                            request_data = json.loads(request_body)
                            question = request_data["question"]
                            if question and len(question) <= 1000:
                                logging.debug("Question:", question)
                                answer = ask_question(question)
                                if answer.get("error"):
                                    status_code = 500
                                else:
                                    status_code = 200
                                body = json.dumps(answer)
                            else:
                                status_code = 422
                                body = json.dumps({"error", "Empty or Missing Question"})
                        except json.JSONDecodeError as e:
                            status_code = 400
                            body = json.dumps({"error": "Invalid Request"})
                    else:
                        status_code = 405
                        body = json.dumps({"error": f"Invalid method {method} for {path}"})
                    
                elif path == "/health":
                    if method == "GET":
                        status_code = 200
                        body = json.dumps({"status": "ok"})
                    else:
                        status_code = 405
                        body = json.dumps({"error": f"Invalid method {method} for {path}"})
                else:
                    status_code = 404
                    body = json.dumps({ "error": f"{path} is not found"})

                response = (f"HTTP/1.1 {status_code} OK\r\n"
                    "Content-Type: application/json\r\n"
                    f"Content-Length: {len(body.encode())}\r\n"
                    "Connection: close\r\n"
                    "\r\n"
                    + body)
                conn.sendall(response.encode())
                conn.close()
    except KeyboardInterrupt:
        print("Closing Server")
    finally:
        sock.close()
    

if __name__ == "__main__":
    process_policy_sections()
    run_api()
