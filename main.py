from api.deepseek_client import call_model
from practice.action_practice import process_action
from practice.practice1 import execute_tool
from prompts.react import PROMPTS
import json

question = input("User: ")
mode = input("Mode: ").strip().lower()
prompts = PROMPTS.get(mode, "not found")
if prompts == "not found":
    print("Mode not found")
    raise SystemExit

messages = [
    {
        "role": "system",
        "content": prompts
    },
    {
        "role": "user",
        "content": question
    }
]

total_tokens = 0
MAX_STEPS = 5

if __name__ == "__main__":
    
    for i in range(1, MAX_STEPS + 1):

        print(f"\n---Step{i}---")

        response = call_model(messages)
        total_tokens += response.usage.total_tokens
        model_output = response.choices[0].message.content
        try:
            action = process_action(model_output)
        except json.JSONDecodeError as e:
            print("Tool Error: ", e)
            break
        if not isinstance(action, dict):
            print("Invalid output: expected a JSON object.")
            break
        print("Thought: ", action.get("thought", "Not provided"))
        print("Model output: ", model_output)

        if "tool" in action and "arguments" in action:
            if mode in ("standard", "cot"):
                print("Tool calls are not allowed.")
                break
            try:
                observation = execute_tool(
                action["tool"], 
                **action["arguments"]
                )
            except (KeyError, TypeError) as e:
                observation = f"Tool Error: {type(e).__name__}: {e}"

            print("Observation: ", observation)
            
            messages.extend([
                {
                    "role": "assistant",
                    "content": model_output
                },
                {
                    "role": "user",
                    "content": f"observation: {observation}"
                }
            ])
        elif "answer" in action:
            print("Final Answer: ", action["answer"])
            break
        else:
            print(response)
            print("Invalid Output")
            break
    else:
        print("Maximum steps reached.")
    print("Total tokens = ", total_tokens)