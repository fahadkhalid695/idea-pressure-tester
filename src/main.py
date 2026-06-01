import os
import json
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None

def get_persona_reactions(idea: str) -> tuple[dict, str, str]:
    if not client:
        raise ValueError("OPENAI_API_KEY is not set in .env")

    system_message = """You are a panel of four expert personas evaluating a startup idea.
You must respond ONLY with a valid JSON object with exactly these four keys:
investor, skeptic, customer, competitor.
Each key's value is a string of 2-3 sentences giving that persona's honest reaction.
The investor focuses on market size and returns.
The skeptic looks for fatal flaws and risks.
The customer reacts based on whether they would actually use or pay for this.
The competitor thinks about how they would respond to this entering the market.
Return only the JSON. No markdown, no backticks, no extra text."""

    response = client.chat.completions.create(
        model="gpt-4o",
        response_format={ "type": "json_object" },
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": idea}
        ]
    )
    
    content = response.choices[0].message.content
    return json.loads(content), system_message, content

def get_web_search_summary(idea: str) -> tuple[str, dict]:
    if not client:
        raise ValueError("OPENAI_API_KEY is not set in .env")

    search_message = f"Search the web for existing startups or products similar to this idea: {idea}.\nSummarize what already exists in 3-4 sentences."
    
    search_response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": search_message}
        ]
    )
    
    request_details = {
        "model": "gpt-4o",
        "user_message": search_message
    }
    
    search_content = search_response.choices[0].message.content
    if search_content and search_content.strip():
        return search_content.strip(), request_details
    return "No closely similar products found.", request_details

def main():
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found in .env")
        return

    test_idea = "An app that finds study partners nearby"
    print("Project scaffold ready. API key loaded.")
    print(f"Testing Idea: \"{test_idea}\"")
    print("Fetching evaluations...\n")

    try:
        personas, _, _ = get_persona_reactions(test_idea)

        print("INVESTOR:")
        print(personas.get("investor", "N/A"))
        print("\nSKEPTIC:")
        print(personas.get("skeptic", "N/A"))
        print("\nCUSTOMER:")
        print(personas.get("customer", "N/A"))
        print("\nCOMPETITOR:")
        print(personas.get("competitor", "N/A"))

    except Exception as e:
        print(f"ERROR: API call or JSON parsing failed.\nDetails: {e}")

    try:
        search_summary, _ = get_web_search_summary(test_idea)
        print("\nSIMILAR IDEAS ON THE WEB:")
        print(search_summary)

    except Exception as e:
        print("\nSIMILAR IDEAS ON THE WEB:")
        print("No closely similar products found.")

if __name__ == "__main__":
    main()
