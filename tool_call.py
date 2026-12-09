import json
from pathlib import Path
from openai import OpenAI

def count_questions():
    file = Path("evals/questions.json")
    questions = json.loads(file.read_text())
    return len(questions)

client = OpenAI()

tools = [
    {
        "type": "function",
        "name": "count_questions",
        "description": "Count the questions in the evaluation dataset.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    }
]

response = client.responses.create(
    model="gpt-5-mini",
    reasoning={"effort": "low"},
    input="How many questions are in my evaluation dataset?",
    tools=tools
)

for item in response.output:
    if item.type != "function_call":
        continue

    if item.name == "count_questions":
        result = count_questions()

        print("Function:", item.name)
        print("Arguments:", item.arguments)
        print("Call ID:", item.call_id)
        print("Result:", result)

final_response = client.responses.create(
        model="gpt-5-mini",
        reasoning={"effort": "low"},
        previous_response_id=response.id,
        input=[
            {
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": str(result)
            }
        ]
    )

print("GPT:", final_response.output_text)