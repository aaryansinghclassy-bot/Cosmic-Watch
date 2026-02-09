import requests
import os

GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_API_URL = 'https://api.groq.com/v1/chat/completions'  # Example endpoint, update if needed


def query_groq_model(user_query, asteroid_data):
    """
    Send the user query and asteroid data to Groq API and return the model's suggestion.
    """
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY not set in environment variables.")

    # Prepare the prompt for the language model
    prompt = f"""
    Asteroid Data: {asteroid_data}\n\nUser Query: {user_query}\n\nBased on the above data and query, provide a relevant suggestion or filtered result. Respond in clear, concise language.
    """

    headers = {
        'Authorization': f'Bearer {GROQ_API_KEY}',
        'Content-Type': 'application/json'
    }
    data = {
        "model": "llama3-8b-8192",  # Example model name, update as needed
        "messages": [
            {"role": "system", "content": "You are an expert asteroid data assistant."},
            {"role": "user", "content": prompt}
        ]
    }
    response = requests.post(GROQ_API_URL, headers=headers, json=data, timeout=30)
    response.raise_for_status()
    result = response.json()
    return result['choices'][0]['message']['content']
