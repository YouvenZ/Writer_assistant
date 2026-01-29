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
from llm_engine import get_cache_path, list_local_models, get_cache_key, get_cached_response, cache_response, save_to_history, log_token_usage, setup_litellm, validate_environment, validate_model_and_keys, get_model_config


# Load environment variables from .env file
load_dotenv()

def preprocess_input_text(text):
    """
    Preprocess input text to remove code block markers if present.
    This handles cases where the input might be wrapped in ```latex ``` or similar.
    """
    # Remove code block markers with various language identifiers
    patterns = [
        r'^```latex\s*\n(.*?)\n```$',
        r'^```tex\s*\n(.*?)\n```$',
        r'^```\s*\n(.*?)\n```$',
        r'^```latex(.*?)```$',
        r'^```tex(.*?)```$',
        r'^```(.*?)```$',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text.strip(), re.DOTALL)
        if match:
            return match.group(1).strip()
    
    return text

def sanitize_latex_output(text):
    """Clean up common LaTeX formatting issues in AI output"""
    # Remove markdown code blocks if present
    text = text.replace("```latex", "").replace("```tex", "").replace("```", "")
    
    # Remove common AI preambles
    preambles = [
        "Here is the improved text:",
        "Here's the improved text:",
        "Here is the expanded text:",
        "Here's the expanded text:",
        "Here is the translation:",
        "Here's the translation:",
        "Here is the summary:",
        "Here's the summary:",
        "Here is the corrected text:",
        "Here's the corrected text:",
        "Here is the reduced text:",
        "Here's the reduced text:",
        "Here is the formal version:",
        "Here's the formal version:",
        "Here is the simplified text:",
        "Here's the simplified text:",
        "Here is a revised version:",
        "Here's a revised version:",
        "Okay, here's",
        "Sure, here's",
        "Here you go:",
    ]
    
    for preamble in preambles:
        if text.strip().startswith(preamble):
            text = text.replace(preamble, "", 1).strip()
    
    # Remove any remaining code block markers
    text = re.sub(r'^```\w*\s*\n', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n```\s*$', '', text, flags=re.MULTILINE)
    text = text.replace("```", "")
    
    return text.strip()

def generate_response_with_retry(prompt, system_prompt="", config=None, max_retries=3):
    """Generate response with retry logic and fallback models"""
    fallback_models = [config["model"]]
    
    # Check if model is local
    model_lower = config["model"].lower()
    is_local = model_lower.startswith("ollama/") or model_lower.startswith("llamafile/")
    
    # Add fallback cloud model if primary is cloud
    if not is_local:
        fallback_models.append("gpt-3.5-turbo")
    
    last_error = None
    
    for retry in range(max_retries):
        for model in fallback_models:
            try:
                current_config = config.copy()
                current_config["model"] = model
                
                if retry > 0 or model != fallback_models[0]:
                    print(f"Attempting with {model}...", file=sys.stderr, flush=True)
                
                return generate_response(prompt, system_prompt, current_config)
                
            except Exception as e:
                last_error = e
                if retry < max_retries - 1 or model != fallback_models[-1]:
                    wait_time = 2 ** retry
                    print(f"Retry in {wait_time}s...", file=sys.stderr, flush=True)
                    time.sleep(wait_time)
                continue
    
    raise last_error

def generate_response(prompt, system_prompt="", config=None):
    """Generate response using LiteLLM"""
    try:
        # Validate model and API keys
        validate_model_and_keys(config["model"])
        
        # Preprocess the prompt to remove code block markers
        prompt = preprocess_input_text(prompt)
        
        # Prepare messages
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # Prepare completion arguments
        completion_kwargs = {
            "model": config["model"],
            "messages": messages,
            "max_tokens": config["max_tokens"],
            "temperature": config["temperature"],
            "stream": config["stream"]
        }
        
        # Check model type and set base URL
        model_lower = config["model"].lower()
        if model_lower.startswith("ollama/"):
            ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            completion_kwargs["api_base"] = ollama_url
        elif model_lower.startswith("llamafile/"):
            llamafile_url = os.getenv("LLAMAFILE_BASE_URL", "http://localhost:8080")
            completion_kwargs["api_base"] = llamafile_url
            # Remove llamafile/ prefix for the actual API call
            completion_kwargs["model"] = config["model"][10:]
        
        # Call LiteLLM completion
        response = completion(**completion_kwargs)
        
        if config["stream"]:
            # Handle streaming response - NO stderr output during streaming
            full_response = ""
            for chunk in response:
                if hasattr(chunk, 'choices') and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if hasattr(delta, 'content') and delta.content:
                        content = delta.content
                        full_response += content
                        print(content, end="", flush=True)
            
            return sanitize_latex_output(full_response)
        else:
            # Handle non-streaming response
            result = response.choices[0].message.content
            
            # Log token usage
            log_token_usage(response, config["model"], "completion")
            
            return sanitize_latex_output(result)
            
    except Exception as e:
        error_msg = f"Error generating response: {str(e)}"
        print(error_msg, file=sys.stderr)
        
        # Provide helpful suggestions based on error type
        error_str = str(e).lower()
        if "404" in error_str or "not found" in error_str:
            print("\nTroubleshooting suggestions:", file=sys.stderr)
            print("1. Check if your API key is correctly set in the .env file", file=sys.stderr)
            print("2. Verify the model name is correct", file=sys.stderr)
            print("3. For Ollama: ensure Ollama is running (ollama serve)", file=sys.stderr)
            print("4. For LlamaFile: ensure LlamaFile is running on the correct port", file=sys.stderr)
            print("5. Use --list-local to see available local models", file=sys.stderr)
        elif "401" in error_str or "authentication" in error_str or "unauthorized" in error_str:
            print("\nAuthentication error - check your API key in .env file", file=sys.stderr)
        elif "429" in error_str or "rate limit" in error_str:
            print("\nRate limit exceeded - wait before retrying or upgrade your plan", file=sys.stderr)
        elif "timeout" in error_str:
            print("\nRequest timed out - try again or use a different model", file=sys.stderr)
        elif "connection" in error_str:
            print("\nConnection error:", file=sys.stderr)
            print("- For cloud models: check your internet connection", file=sys.stderr)
            print("- For Ollama: ensure Ollama is running (ollama serve)", file=sys.stderr)
            print("- For LlamaFile: ensure LlamaFile is running", file=sys.stderr)
        
        raise

def get_system_prompts():
    """Define system prompts for different actions"""
    return {
        "improve": "You are a LaTeX writing assistant. Improve the given text while maintaining its LaTeX formatting. Focus on clarity, grammar, and academic style. Return only the improved text without explanations or code blocks.",
        "explain": "You are a LaTeX expert. Explain the given LaTeX code clearly and concisely. Provide practical insights about what the code does. Return your explanation in plain text.",
        "translate": "You are a translator. Translate the given text while preserving all LaTeX commands and formatting exactly as they are. Return only the translated text without explanations or code blocks.",
        "proofread": "You are a proofreader. Correct grammar, spelling, and punctuation errors in the given text while maintaining LaTeX formatting. Return only the corrected text without explanations or code blocks.",
        "expand": "You are a writing assistant. Expand the given text with more detail and examples while maintaining the same tone and LaTeX formatting. Return only the expanded text without explanations or code blocks.",
        "summarize": "You are a summarization expert. Create a concise summary of the given text while preserving important LaTeX formatting. Return only the summary without explanations or code blocks.",
        "reduce": "You are an editor. Reduce the given text to its core statements while maintaining LaTeX formatting and essential information. Return only the reduced text without explanations or code blocks.",
        "check_logic": "You are a logic checker. Analyze the given text for logical mistakes, inconsistencies, and fallacies. Point out issues clearly in plain text.",
        "make_formal": "You are a writing assistant. Rewrite the given text in a formal academic style while maintaining LaTeX formatting. Return only the rewritten text without explanations or code blocks.",
        "simplify": "You are a writing assistant. Simplify the given text to make it more accessible while preserving technical accuracy and LaTeX formatting. Return only the simplified text without explanations or code blocks.",
        "custom": "You are a helpful LaTeX writing assistant. Follow the user's instructions carefully. Return only the requested output without additional explanations or code blocks unless specifically asked."
    }

def show_usage_statistics():
    """Display token usage statistics"""
    try:
        usage_file = get_cache_path() / "token_usage.log"
        if not usage_file.exists():
            print("No usage statistics available yet.", file=sys.stderr)
            return
        
        total_tokens = 0
        model_usage = {}
        action_usage = {}
        
        with open(usage_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    tokens = entry.get('total_tokens', 0)
                    total_tokens += tokens
                    
                    model = entry.get('model', 'unknown')
                    model_usage[model] = model_usage.get(model, 0) + tokens
                    
                    action = entry.get('action', 'unknown')
                    action_usage[action] = action_usage.get(action, 0) + tokens
                except:
                    continue
        
        print("\n=== Token Usage Statistics ===", file=sys.stderr)
        print(f"Total tokens used: {total_tokens:,}", file=sys.stderr)
        
        print("\nBy model:", file=sys.stderr)
        for model, tokens in sorted(model_usage.items(), key=lambda x: x[1], reverse=True):
            print(f"  {model}: {tokens:,} tokens", file=sys.stderr)
        
        print("\nBy action:", file=sys.stderr)
        for action, tokens in sorted(action_usage.items(), key=lambda x: x[1], reverse=True):
            print(f"  {action}: {tokens:,} tokens", file=sys.stderr)
        
        print("==============================\n", file=sys.stderr)
        
    except Exception as e:
        print(f"Error reading usage statistics: {e}", file=sys.stderr)

def clear_cache():
    """Clear all cached responses"""
    try:
        cache_dir = get_cache_path()
        cache_files = list(cache_dir.glob("*.pkl"))
        
        if not cache_files:
            print("No cached responses to clear.", file=sys.stderr)
            return
        
        for cache_file in cache_files:
            cache_file.unlink()
        
        print(f"Cleared {len(cache_files)} cached response(s).", file=sys.stderr)
    except Exception as e:
        print(f"Error clearing cache: {e}", file=sys.stderr)

def main():
    parser = argparse.ArgumentParser(
        description="LiteLLM Helper for TeXstudio - AI-powered LaTeX text processing with local model support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Improve text with GPT-4:
    python litellm_script.py "Your text" --action improve --model gpt-4
  
  Use Ollama with specific model:
    python litellm_script.py "Your text" --action expand --model ollama/gemma2:2b
  
  Use LlamaFile with specific model:
    python litellm_script.py "Your text" --action translate --model llamafile/model-name
  
  List available local models:
    python litellm_script.py --list-local
  
  View statistics:
    python litellm_script.py --show-usage
        """
    )
    
    parser.add_argument("text", nargs='?', default="", help="Text to process")
    parser.add_argument("--action", default="improve", 
                       choices=["improve", "explain", "translate", "proofread", "expand", 
                               "summarize", "reduce", "check_logic", "make_formal", "simplify", "custom"],
                       help="Action to perform on the text")
    parser.add_argument("--language", default="english", help="Target language for translation")
    parser.add_argument("--custom-prompt", help="Custom prompt for custom action")
    parser.add_argument("--model", help="LLM model to use (e.g., gpt-4, ollama/gemma2:2b, llamafile/model)")
    parser.add_argument("--list-local", action="store_true", help="List all available local models and exit")
    parser.add_argument("--temperature", type=float, help="Temperature for generation (0.0-1.0)")
    parser.add_argument("--max-tokens", type=int, help="Maximum tokens to generate")
    parser.add_argument("--stream", action="store_true", help="Enable streaming output for real-time results")
    parser.add_argument("--keep-original", action="store_true", help="Keep original text in output")
    parser.add_argument("--debug", action="store_true", help="Enable debug output")
    parser.add_argument("--use-cache", action="store_true", help="Use cached responses when available (valid for 24h)")
    parser.add_argument("--save-history", action="store_true", help="Save edit to history for review")
    parser.add_argument("--show-usage", action="store_true", help="Show token usage statistics and exit")
    parser.add_argument("--clear-cache", action="store_true", help="Clear all cached responses and exit")
    parser.add_argument("--retry", action="store_true", help="Enable retry logic with fallback models on failure")
    
    args = parser.parse_args()
    
    # Handle utility commands
    if args.list_local:
        list_local_models()
        return
    
    if args.show_usage:
        show_usage_statistics()
        return
    
    if args.clear_cache:
        clear_cache()
        return
    
    # Validate we have text to process
    if args.text == "":
        print("Error: No text provided to process", file=sys.stderr)
        parser.print_help(sys.stderr)
        sys.exit(1)
    
    # Enable debug mode if requested
    if args.debug:
        litellm.set_verbose = True
        print("Debug mode enabled", file=sys.stderr)
    
    # Setup LiteLLM
    setup_litellm()
    
    # Validate environment
    env_issues = validate_environment()
    for issue in env_issues:
        print(issue, file=sys.stderr)
    
    # Get configuration
    config = get_model_config(args)
    
    if args.debug:
        print(f"Configuration: {json.dumps(config, indent=2)}", file=sys.stderr)
    
    # Get system prompts
    system_prompts = get_system_prompts()
    
    # Prepare prompts based on action
    if args.action == "translate":
        system_prompt = system_prompts["translate"]
        user_prompt = f"Translate the following text to {args.language}:\n\n{args.text}"
    elif args.action == "custom" and args.custom_prompt:
        system_prompt = system_prompts["custom"]
        user_prompt = f"{args.custom_prompt}\n\n{args.text}"
    else:
        system_prompt = system_prompts.get(args.action, system_prompts["improve"])
        user_prompt = args.text
    
    # Check cache if enabled
    response = None
    if args.use_cache:
        cache_key = get_cache_key(user_prompt, system_prompt, config)
        response = get_cached_response(cache_key)
        if response and args.debug:
            print("Using cached response", file=sys.stderr)
    
    # Generate response if not cached
    if response is None:
        try:
            if args.retry:
                response = generate_response_with_retry(user_prompt, system_prompt, config)
            else:
                response = generate_response(user_prompt, system_prompt, config)
            
            # Cache the response if caching is enabled and not streaming
            if args.use_cache and not config["stream"] and response:
                cache_key = get_cache_key(user_prompt, system_prompt, config)
                cache_response(cache_key, response)
                
        except Exception as e:
            print(f"Failed to generate response: {str(e)}", file=sys.stderr)
            sys.exit(1)
    
    # Save to history if enabled
    if args.save_history and response:
        save_to_history(args.text, response, config, args.action)
    
    # Output response (for non-streaming mode)
    if not config["stream"] and response:
        print(response, flush=True)

if __name__ == "__main__":
    main()