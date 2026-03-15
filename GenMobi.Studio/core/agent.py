from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()
import os

def init_agent():
    llm = init_chat_model(
        model_provider=os.getenv("MODEL_PROVIDER"),
        model=os.getenv("MAIN_MODEL"),
        base_url=os.getenv("BASE_URL"),
        api_key=os.getenv("API_KEY"),
    )
    return llm

def init_qwen():
    llm = init_chat_model(
        model_provider="openai",
        model="qwen2.5-coder-7b-instruct",
        base_url=os.getenv("SECONDARY_BASE_URL"),
        api_key=os.getenv("API_KEY"),
    )
    return llm


def init_openrouter():
    llm = init_chat_model(
        model_provider=os.getenv("MODEL_PROVIDER"),
        model=os.getenv("OPENROUTER_MODEL"),
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )
    return llm


def init_gemini(tools=None):
    provider = os.getenv("GEMINI_MODEL_PROVIDER", "google_genai")
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # Sometimes user uses "gemini-3-flash" which is invalid on v1beta.
    # We override it to 2.5 flash or another valid model.
    if "gemini-3" in model_name:
        model_name = "gemini-2.5-flash"

    api_keys = []
    
    primary_key = os.getenv("GEMINI_API_KEY")
    if primary_key:
        api_keys.append(primary_key)
        
    for key, value in os.environ.items():
        if key.startswith("GEMINI_API_KEY") and key != "GEMINI_API_KEY" and value.strip():
            # Clean up the key string properly
            clean_value = value.strip().split("#")[0].strip()
            # If quotes remain, strip them too
            if clean_value.startswith('"') and clean_value.endswith('"'):
                clean_value = clean_value[1:-1]
            if clean_value not in api_keys and clean_value:
                api_keys.append(clean_value)
                
    if not api_keys:
        raise ValueError("No GEMINI_API_KEY found in environment variables.")

    def _build_llm(api_key):
        llm = init_chat_model(
            model_provider=provider,
            model=model_name,
            api_key=api_key,
        )
        if tools:
            return llm.bind_tools(tools)
        return llm

    primary_llm = _build_llm(api_keys[0])
    
    if len(api_keys) > 1:
        fallbacks = [_build_llm(key) for key in api_keys[1:]]
        return primary_llm.with_fallbacks(fallbacks)
        
    return primary_llm