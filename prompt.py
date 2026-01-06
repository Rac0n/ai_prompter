import os
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY not found in environment")

client = OpenAI(api_key=api_key)

def run_prompt(prompt_file, output_name):
    with open(prompt_file, "r", encoding="utf-8") as f:
        prompt = f.read()

    response = client.chat.completions.create(
        model="gpt-5.1",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.4
    )

    output = response.choices[0].message.content
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

    log_md = f"""# AI Generation Log

**Model:** GPT-5.1  
**Timestamp:** {timestamp}  
**Prompt File:** {prompt_file}

---

## Prompt
```markdown
{prompt}
Response
{output}
"""
    os.makedirs("logs", exist_ok=True)
    out_path = f"logs/{output_name}.md"

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(log_md)

    print(f"✅ Saved log to {out_path}")



#run_prompt("planning/prompts/planning_v3.md", "planning_v3")
run_prompt("implementation/prompts/implementation_v3.md", "implementation_v3")