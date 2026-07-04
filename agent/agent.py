import os
import time
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
import tools

# Load environment variables from .env
load_dotenv()

def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file. Please add your key there.")
    
    # Initialize and return the Google GenAI Client
    return genai.Client(api_key=api_key)

def generate_new_topics(client, past_topics: list) -> list:
    """
    Topic Generator Agent: Queries gemini-3.1-flash-lite to suggest 5 new trending research topics
    that are not in the past_topics list. Uses structured JSON output.
    """
    prompt = (
        "You are a Trend Analyst and Planning Agent. Your job is to suggest 5 cutting-edge, "
        "valuable, and highly interesting research topics in artificial intelligence, technology, "
        "science, or computing. They must be suitable for deep research.\n\n"
        "Here are the topics we have already researched:\n"
        f"{', '.join(past_topics) if past_topics else 'None'}\n\n"
        "Please suggest 5 new, distinct topics that do NOT overlap with the list above. "
        "Format your output as a simple JSON array of strings, like this:\n"
        '[\"Topic A\", \"Topic B\", \"Topic C\", \"Topic D\", \"Topic E\"]\n'
        "Return ONLY the raw JSON array (no markdown code blocks, no backticks, no other text)."
    )
    
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.75 # Higher temperature for creativity
            )
        )
        
        topics = json.loads(response.text)
        if isinstance(topics, list):
            return [str(t) for t in topics]
    except Exception as e:
        print(f"[Warning] Failed to generate topics: {str(e)}")
        
    # Fallback default topics if JSON parsing fails
    return [
        "Neuro-Symbolic Artificial Intelligence Developments",
        "Next-Generation Solid-State Battery Breakthroughs",
        "Zero-Trust Cloud Security Architectures in 2026",
        "Post-Quantum Cryptography Implementation Standards",
        "Edge Computing AI Chips and Frameworks"
    ]

def send_message_with_retry(chat, prompt, max_retries=5):
    """
    Wraps chat.send_message in a retry loop with exponential backoff
    to handle transient 503 (UNAVAILABLE) and 429 (RESOURCE_EXHAUSTED) errors.
    """
    delay = 3
    for attempt in range(max_retries):
        try:
            return chat.send_message(prompt)
        except Exception as e:
            err_str = str(e)
            is_transient = any(msg in err_str for msg in ["503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "experiencing high demand"])
            
            if is_transient and attempt < max_retries - 1:
                print(f"\n[API Notice] Transient error encountered: {err_str.strip()}")
                print(f"[Retry] Waiting {delay} seconds before retrying (Attempt {attempt + 1}/{max_retries})...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                raise e
                
    # Final try that raises the error if it still fails
    return chat.send_message(prompt)

def run_research(topic: str):
    print(f"\n[Agent Initialization] Preparing agent for topic: '{topic}'...")
    try:
        client = get_client()
        
        # System instruction to guide the agent behavior
        system_instruction = (
            "You are an expert autonomous research agent. Your task is to conduct deep research "
            "on the topic requested by the user and write a detailed, professional markdown report.\n\n"
            "Here is your workflow:\n"
            "1. Search the web for the topic using the 'search_web' tool to find current information and high-quality URLs.\n"
            "2. Read/scrape the contents of the most promising URLs using the 'scrape_webpage' tool to gather detailed research.\n"
            "3. Synthesize the findings into a comprehensive research report. Do not just copy-paste; write in your own words, maintaining professional tone.\n"
            "4. Save the report to disk using the 'write_markdown_report' tool. Choose a clean snake_case filename (e.g. quantum_computing_2026.md).\n"
            "5. The report MUST include:\n"
            "   - A clear, engaging Title\n"
            "   - Introduction\n"
            "   - Detailed analysis split into logical sections (e.g. Key developments, applications, challenges)\n"
            "   - Sources & Citations section with links to the URLs you scraped\n"
            "   - Conclusion\n"
            "6. Once you've successfully saved the report, present a summary of the findings and confirm the exact filename you saved it to."
        )
        
        # Configure model parameters and register tools
        # We use gemini-flash-latest which is highly stable and supports tool calling.
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[tools.search_web, tools.scrape_webpage, tools.write_markdown_report],
            temperature=0.2 # Lower temperature for more factual and analytical research
        )
        
        print("[Agent Running] Initiating ReAct execution loop...\n")
        # Under the google-genai SDK, chat.create automatically handles the Automatic Function Calling loop.
        chat = client.chats.create(model="gemini-3.1-flash-lite", config=config)
        
        prompt = f"Please research the following topic and write a report: {topic}"
        response = send_message_with_retry(chat, prompt)
        
        print("\n" + "="*50)
        print("[Agent Finish] Process complete! Agent response below:")
        print("="*50)
        print("Response Text:", response.text)
        print("Response object:", repr(response))
        if hasattr(response, 'candidates') and response.candidates:
            print("Candidates:", response.candidates)
        print("="*50)
        
    except Exception as e:
        print(f"\n[Error] Agent execution failed: {str(e)}")
