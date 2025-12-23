from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
import os
import json
from dotenv import load_dotenv
import ast

load_dotenv()

template = (
    "You are an expert chef and data extraction AI. "
    "Extract the recipe data from this HTML: {dom_content}. "
    "Return ONLY a valid JSON object. Do not include any words before or after the JSON. "
    "Format: {{\"recipe_name\": \"\", \"prep_time\": \"\", \"cook_time\": \"\", \"ingredients\": [], \"instructions\": []}}"
)

def parse_with_ai(dom_chunks):
    api_key = os.getenv("GOOGLE_API_KEY")
    model = ChatGoogleGenerativeAI(model="models/gemini-3-flash-preview", google_api_key=api_key)
    
    prompt = ChatPromptTemplate.from_template(template)
    chain = prompt | model
    
    try:
        response = chain.invoke({"dom_content": dom_chunks[0]})
        
        # --- TYPE GUARD: Extract text from any response format ---
        if isinstance(response.content, list):
            # If Gemini sends a list of blocks, combine only the text blocks
            raw_text = "".join([block.get("text", "") if isinstance(block, dict) else str(block) 
                               for block in response.content])
        else:
            # Standard single string response
            raw_text = str(response.content)

        # Now we can safely use .strip()
        raw_text = raw_text.strip()
        
        # Clean up Markdown if AI added it
        if "```" in raw_text:
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
        
        # Final JSON validation
        final_json = raw_text.strip()
        json.loads(final_json) 
        return final_json

    except Exception as e:
        return json.dumps({"error": f"AI failed: {str(e)}"})