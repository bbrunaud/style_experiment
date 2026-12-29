import base64

from google import genai
from config import GEMINI_API_KEY, GEMINI_MODEL


client = genai.Client(api_key=GEMINI_API_KEY)


def generate_structured_response(
    image_bytes: bytes,
    mime_type: str,
    prompt: str,
    response_schema: dict
) -> str:

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    response = client.interactions.create(
        model=GEMINI_MODEL,
        input=[
            {
                "type": "text",
                "text": prompt
            },
            {
                "type": "image",
                "data": image_base64,
                "mime_type": mime_type
            }
        ],
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": response_schema
        },

    )

    # Report token usage
    usage = response.usage
    
    if usage:
        print("\n--- Gemini Usage ---")
        print(f"Input tokens:  {usage.total_input_tokens}")
        print(f"Output tokens: {usage.total_output_tokens}")
        print(f"Total tokens:  {usage.total_tokens}")
        print("--------------------\n")
    else:
        print("Gemini usage information unavailable.")


    return response.output_text