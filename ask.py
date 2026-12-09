from openai import OpenAI
from pydantic import BaseModel

class Answer(BaseModel):
    answer: str
    sources: list[str]
    answerable: bool

client = OpenAI()

response = client.responses.parse(
    model="gpt-5-mini",
    reasoning={"effort": "low"},
    text_format=Answer,
    instructions="""
        Answer using only the supplied documentation.
        If the answer is available, set answerable to true
        and include supporting source URLs.
        Otherwise, set answerable to false, return
        "Not in the docs." and an empty sources list.
    """,
    input="""
        Documentation:
        Preside passes all attributes defined on a form field
        to the form control through the args struct.

        Source:
        https://docs.preside.org/devguides/presideforms/controls.html

        Question:
        What do isFirst and isLast do in
        pixl8crm.forms.formFieldLayoutColumns?
    """
)

result = response.output_parsed

if result is None:
    raise RuntimeError("No structured answer returned")

print(result.model_dump_json(indent=2))

usage = response.usage

print("\n--- Token Usage ---")
print("Input tokens:", usage.input_tokens)
print("Output tokens:", usage.output_tokens)
print("Reasoning tokens:", usage.output_tokens_details.reasoning_tokens)
print("Total tokens:", usage.total_tokens)

INPUT_PRICE = 0.25
OUTPUT_PRICE = 2.00

input_cost = usage.input_tokens * INPUT_PRICE / 1_000_000
output_cost = usage.output_tokens * OUTPUT_PRICE / 1_000_000
total_cost = input_cost + output_cost

print(f"\nEstimated cost: ${total_cost:.8f}")