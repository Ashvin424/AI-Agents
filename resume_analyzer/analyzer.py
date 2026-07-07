from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

# This reads the .env file and loads the values
load_dotenv("../.env")

# Now get the key from environment — not hardcoded
API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY)

# This is our carefully engineered prompt
# Notice {resume_text} — we'll replace that with actual resume later

ANALYSIS_PROMPT = """
You are an expert HR manager and career coach with 10 years of experience 
reviewing resumes for top tech companies.

Analyze the resume below and respond in EXACTLY this format, 
nothing more, nothing less:

STRENGTHS:
- point 1
- point 2
- point 3

WEAKNESSES:
- point 1
- point 2
- point 3

SUGGESTIONS:
- point 1
- point 2
- point 3

SCORE: X/10

REASON FOR SCORE:
One sentence explaining the score.

___
RESUME:
{resume_text}

"""

def analyze_resume(resume_text):
    # Replace {resume_text} placeholder with actual resume
    prompt = ANALYSIS_PROMPT.replace("{resume_text}", resume_text)
    
    try:
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt
        )
        return response.text
    
    except Exception as e:
        return f"Error: {e}"
    
def get_resume_input():
    print("Paste your resume text below.")
    print("When done, type 'DONE' on a new line and press Enter:\n")
    
    lines=[]
    
    while True:
        line = input()
        if line.strip().upper() == "DONE":
            break
        lines.append(line)
        
    # Join all lines into one big string
    return "\n".join(lines)

def main():
    print("=== AI Resume Analyzer ===\n")
    
    resume_text = get_resume_input()
    
    if not resume_text.strip():
        print("no resume text provided!!")
        return
    
    print("\nAnalyzing your resume...\n")
    
    result = analyze_resume(resume_text)
    
    print("="*50)
    print(result)
    
    # Ask if they want to save the result
    save = input("\nSave this analysis? (yes/no): ")
    if save.lower() == "yes":
        with open("analysis_result.txt", "w") as f:
            f.write(result)
        print("Saved to analysis_result.txt ✅")
        

if __name__ == "__main__":
    main()

