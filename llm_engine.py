import os
import sys
import argparse
from dotenv import load_dotenv
import litellm
from litellm import completion
import json
import hashlib
import pickle
import time
from pathlib import Path
import datetime
import requests
import re

# Load environment variables from .env file
load_dotenv()

def get_cache_path():
    """Get cache directory path"""
    cache_dir = Path.home() / ".litellm_texstudio_cache"
    cache_dir.mkdir(exist_ok=True)
    return cache_dir

def get_ollama_models():
    """Get list of available Ollama models"""
    try:
        ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [model['name'] for model in data.get('models', [])]
            return models
        return []
    except Exception as e:
        return []

def get_llamafile_models():
    """Get list of available LlamaFile models"""
    try:
        llamafile_url = os.getenv("LLAMAFILE_BASE_URL", "http://localhost:8080")
        response = requests.get(f"{llamafile_url}/v1/models", timeout=5)
        if response.status_code == 200:
            data = response.json()
            models = [model['id'] for model in data.get('data', [])]
            return models
        return []
    except Exception as e:
        return []

def list_local_models():
    """List all available local models"""
    print("\n=== Available Local Models ===", file=sys.stderr)
    
    ollama_models = get_ollama_models()
    if ollama_models:
        print("\nOllama models:", file=sys.stderr)
        for model in ollama_models:
            print(f"  - ollama/{model}", file=sys.stderr)
    else:
        print("\nNo Ollama models found. Is Ollama running?", file=sys.stderr)
    
    llamafile_models = get_llamafile_models()
    if llamafile_models:
        print("\nLlamaFile models:", file=sys.stderr)
        for model in llamafile_models:
            print(f"  - llamafile/{model}", file=sys.stderr)
    else:
        print("\nNo LlamaFile models found. Is LlamaFile running?", file=sys.stderr)
    
    print("==============================\n", file=sys.stderr)

def get_cache_key(prompt, system_prompt, config):
    """Generate cache key from inputs"""
    cache_string = f"{prompt}:{system_prompt}:{config['model']}:{config['temperature']}"
    return hashlib.md5(cache_string.encode()).hexdigest()

def get_cached_response(cache_key):
    """Retrieve cached response if available and not expired"""
    cache_file = get_cache_path() / f"{cache_key}.pkl"
    if cache_file.exists():
        try:
            with open(cache_file, 'rb') as f:
                cached_data = pickle.load(f)
                # Check if cache is less than 24 hours old
                if time.time() - cached_data['timestamp'] < 86400:
                    return cached_data['response']
        except Exception:
            pass
    return None

def cache_response(cache_key, response):
    """Cache the response"""
    try:
        cache_file = get_cache_path() / f"{cache_key}.pkl"
        with open(cache_file, 'wb') as f:
            pickle.dump({
                'response': response,
                'timestamp': time.time()
            }, f)
    except Exception as e:
        pass

def save_to_history(original_text, modified_text, config, action):
    """Save edit history"""
    try:
        history_dir = get_cache_path() / "history"
        history_dir.mkdir(exist_ok=True)
        
        history_entry = {
            'timestamp': datetime.datetime.now().isoformat(),
            'original': original_text[:500],  # Limit size
            'modified': modified_text[:500],
            'model': config['model'],
            'action': action,
            'temperature': config['temperature'],
            'max_tokens': config['max_tokens']
        }
        
        filename = f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(history_dir / filename, 'w', encoding='utf-8') as f:
            json.dump(history_entry, f, indent=2, ensure_ascii=False)
    except Exception as e:
        pass

def log_token_usage(response, model, action):
    """Log token usage for cost tracking"""
    try:
        usage_file = get_cache_path() / "token_usage.log"
        
        if hasattr(response, 'usage') and response.usage:
            usage_info = {
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'model': model,
                'action': action,
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'total_tokens': response.usage.total_tokens
            }
            
            with open(usage_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(usage_info) + '\n')
                
            if os.getenv("SHOW_TOKEN_USAGE", "false").lower() == "true":
                print(f"\nToken Usage - Prompt: {usage_info['prompt_tokens']}, "
                      f"Completion: {usage_info['completion_tokens']}, "
                      f"Total: {usage_info['total_tokens']}", file=sys.stderr)
    except Exception as e:
        pass

def setup_litellm():
    """Configure LiteLLM with environment variables"""
    openai_key = os.getenv("OPENAI_API_KEY", "")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
    google_key = os.getenv("GOOGLE_API_KEY", "")
    cohere_key = os.getenv("COHERE_API_KEY", "")
    replicate_key = os.getenv("REPLICATE_API_TOKEN", "")
    
    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
    if anthropic_key:
        os.environ["ANTHROPIC_API_KEY"] = anthropic_key
    if google_key:
        os.environ["GOOGLE_API_KEY"] = google_key
    if cohere_key:
        os.environ["COHERE_API_KEY"] = cohere_key
    if replicate_key:
        os.environ["REPLICATE_API_TOKEN"] = replicate_key

def validate_environment():
    """Validate environment setup before execution"""
    issues = []
    # Silently handle missing .env file
    return issues

def validate_model_and_keys(model):
    """Validate that we have the necessary API keys for the specified model"""
    model_lower = model.lower()
    
    # Check if model starts with ollama/ or llamafile/
    if model_lower.startswith("ollama/") or model_lower.startswith("llamafile/"):
        return
    
    # Check for specific cloud providers
    if model_lower.startswith("gpt-") or model_lower.startswith("openai/"):
        if not os.getenv("OPENAI_API_KEY"):
            raise ValueError("OpenAI API key required for OpenAI models. Set OPENAI_API_KEY in your .env file.")
    elif model_lower.startswith("claude-") or model_lower.startswith("anthropic/"):
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise ValueError("Anthropic API key required for Claude models. Set ANTHROPIC_API_KEY in your .env file.")
    elif model_lower.startswith("gemini-") or model_lower.startswith("google/"):
        if not os.getenv("GOOGLE_API_KEY"):
            raise ValueError("Google API key required for Gemini models. Set GOOGLE_API_KEY in your .env file.")
    elif model_lower.startswith("command-") or model_lower.startswith("cohere/"):
        if not os.getenv("COHERE_API_KEY"):
            raise ValueError("Cohere API key required for Cohere models. Set COHERE_API_KEY in your .env file.")

def get_model_config(args):
    """Get model configuration from command line args or environment"""
    model = args.model
    
    # Use default if no model specified
    if not model:
        model = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
    
    # Only print in debug mode or non-streaming mode
    if args.debug:
        print(f"Using model: {model}", file=sys.stderr)
    
    return {
        "model": model,
        "max_tokens": args.max_tokens or int(os.getenv("MAX_TOKENS", "1000")),
        "temperature": args.temperature if args.temperature is not None else float(os.getenv("TEMPERATURE", "0.7")),
        "stream": args.stream or os.getenv("STREAM", "false").lower() == "true",
        "keep_original": args.keep_original
    }

