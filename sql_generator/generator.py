from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

# load .env and get api key
load_dotenv("../.env")
API_KEY = os.getenv("GEMINI_API_KEY")

# Create client using api key
client = genai.Client(api_key=API_KEY)

DATABASE_SCHEMA = """
TABLE: users
COLUMNS: id, name, email, city, signup_date

TABLE: products
COLUMNS: id, name, price, category, stock

TABLE: orders
COLUMNS: id, user_id, product_id, quantity, total_price, order_date, status

"""

SYSTEM_PROMPT = f"""
You are an expert SQL developer.

You have access to this database schema:
{DATABASE_SCHEMA}

RULES:
- Only respond with a valid SQL query
- No explanation unless the user asks for one
- Use proper SQL formatting with each clause on a new line
- If the request cannot be answered with the given tables, respond with exactly: "Cannot generate query - data not available"

"""

def generate_sql(user_request):
    print("\nGenerating SQL Query")
    
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=user_request,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )
        
        return response.text
    except Exception as e:
        return f"Error: {e}"

def generate_explanation(sql_query):
    print("\nGenerating Explanation...")
    
    content = f"Explain this sql query in simple term: {sql_query}"
    
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=content,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )
        
        return response.text
    except Exception as e:
        return f"Error: {e}"

def main():
    print("=== SQL Query Generator ===")
    print("Describe what data you want in plain English.")
    print("Type 'quit' to exit.\n")
    
    while True:
        user_request= input("What do you want to know?\n").strip()
        
        if not user_request:
            continue
        
        if user_request.lower() == "quit":
            print("GoodBye!!")
            break
        
        sql_query = generate_sql(user_request)
        
        print("="*50)
        print(sql_query)
        print("="*50)
        
        #If user want explaination:
        explain = input("\nWant an explanation? (Yes / No): ")
        
        if explain.lower() =="yes":
            explanation = generate_explanation(sql_query)
            
            print(f"\n{explanation}\n")
            
if __name__ == "__main__":
    main()