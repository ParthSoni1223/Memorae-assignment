import os
from openai import OpenAI
from dotenv import load_dotenv

# Initialize the client with your API key
load_dotenv(override=True)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

try:
    # Make the API call using the fast, standard gpt-4o-mini model
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": "Hi"}
        ]
    )

    # Print the reply
    print("API Connection Successful!")
    print(f"Reply: {completion.choices[0].message.content}")

except Exception as e:
    print(f"Error testing API key: {e}")