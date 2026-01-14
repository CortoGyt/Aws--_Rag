import os
from dotenv import load_dotenv
from langfuse import Langfuse
from huggingface_hub import InferenceClient

load_dotenv()

# Langfuse
langfuse = Langfuse(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv("LANGFUSE_HOST"),
)

# HuggingFace LLM
hf_client = InferenceClient(api_key=os.environ["HF_TOKEN"])
