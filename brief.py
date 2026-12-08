import anthropic
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1024,
    messages=[
        {"role": "user", "content": "In two sentences, what does Nvidia sell?"},
    ],
)

text = "".join(block.text for block in message.content if block.type == "text")
print(text)
print(f"\nTokens: {message.usage.input_tokens} in, {message.usage.output_tokens} out")