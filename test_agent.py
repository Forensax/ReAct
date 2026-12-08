import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from agent import run


class ChatCompletionMessage:
    def __init__(self, role, content=None, tool_calls=None):
        self.data = {"role": role, "content": content, "tool_calls": tool_calls}
        self.content = content
        self.tool_calls = [SimpleNamespace(id=c["id"], function=SimpleNamespace(**c["function"]))
                           for c in tool_calls or []]

    def model_dump(self, exclude_none=True):
        return {k: v for k, v in self.data.items() if v is not None}


def tool_message(call_id, operation, a, b):
    return ChatCompletionMessage(role="assistant", tool_calls=[{
        "id": call_id, "type": "function", "function": {
            "name": "calculate", "arguments": json.dumps({
                "operation": operation, "a": a, "b": b
            })
        }
    }])


class ReActTest(unittest.TestCase):
    def test_two_step_loop(self):
        client = Mock()
        responses = iter([
            tool_message("call_1", "add", 23, 19),
            tool_message("call_2", "multiply", 42, 3),
            ChatCompletionMessage(role="assistant", content="126"),
        ])
        observations = []

        def completion(**kwargs):
            observations.append([m["content"] for m in kwargs["messages"]
                                 if m["role"] == "tool"])
            return SimpleNamespace(choices=[SimpleNamespace(message=next(responses))])

        client.chat.completions.create.side_effect = completion
        self.assertEqual(run("先计算23+19，再将结果乘以3", client, "mock"), "126")
        self.assertEqual(observations, [[], ["42"], ["42", "126"]])


if __name__ == "__main__":
    unittest.main()
