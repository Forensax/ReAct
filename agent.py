import json
import os


def calculate(operation, a, b):
    if operation == "add":
        return a + b
    if operation == "multiply":
        return a * b
    raise ValueError("Unsupported operation")


TOOLS = [{"type": "function", "function": {
    "name": "calculate",
    "description": "Add or multiply two numbers.",
    "parameters": {"type": "object", "properties": {
        "operation": {"type": "string", "enum": ["add", "multiply"]},
        "a": {"type": "number"},
        "b": {"type": "number"}
    }, "required": ["operation", "a", "b"], "additionalProperties": False}
}}]


def run(question, client, model):
    messages = [
        {"role": "system", "content": "你是一个助手。计算时必须调用工具，每次只执行一步，根据上一步结果决定下一步，最后用中文回答。"},
        {"role": "user", "content": question},
    ]
    for _ in range(8):
        # Reason: 由模型决定调用工具还是直接回答。
        response = client.chat.completions.create(
            model=model, messages=messages, tools=TOOLS,
            parallel_tool_calls=False,
        )
        message = response.choices[0].message
        messages.append(message.model_dump(exclude_none=True))
        if not message.tool_calls:
            return message.content or "模型未返回文本。"
        for call in message.tool_calls:
            # Act: 解析工具参数并执行。
            args = json.loads(call.function.arguments)
            print(f"Action: {call.function.name}({args})")
            if call.function.name != "calculate":
                raise ValueError("Unknown tool")
            result = calculate(**args)
            # Observe: 将工具结果反馈给模型。
            print(f"Observation: {result}")
            messages.append({"role": "tool", "tool_call_id": call.id,
                             "content": json.dumps(result)})
    raise RuntimeError("达到最大执行轮数")


if __name__ == "__main__":
    from openai import OpenAI
    client = OpenAI()
    question = input("请输入任务（回车使用默认示例）：") or "先计算23+19，再将结果乘以3。"
    print("Final:", run(question, client, os.getenv("OPENAI_MODEL", "gpt-4.1-mini")))
