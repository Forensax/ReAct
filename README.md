# ReAct — Minimal ReAct Agent

一个最小化的 Python ReAct 智能体教学示例：不使用 LangChain 等 Agent 框架，仅依赖 OpenAI SDK。模型决定下一步行动，Python 执行工具，再将观察结果交回模型。

## 工作流程

```mermaid
flowchart LR
    A[用户任务] --> B[模型决策 Reason]
    B -->|工具调用| C[执行工具 Act]
    C --> D[工具结果 Observe]
    D --> B
    B -->|任务完成| E[最终答案]
```

## 运行（Windows PowerShell）

需要 Python 3.9+ 和可调用所选模型的 API Key。API 使用可能产生费用，ChatGPT 订阅不包含 API 额度。

```powershell
git clone https://github.com/Forensax/ReAct.git
cd ReAct
python -m pip install -r requirements.txt
$env:OPENAI_API_KEY = "你的 API Key"
$env:OPENAI_MODEL = "gpt-4.1-mini"
python agent.py
```

Linux/macOS 使用 `export OPENAI_API_KEY="你的 API Key"`、`export OPENAI_MODEL="gpt-4.1-mini"`。兼容 Chat Completions 工具调用的其他服务可尝试设置 `OPENAI_BASE_URL` 和相应模型名、密钥。默认模型需要账户有权限访问。

## 示例

输入：先计算23+19，再将结果乘以3。

预期工具日志（具体格式与模型行为可能不同）：

```text
Action: calculate({'operation': 'add', 'a': 23, 'b': 19})
Observation: 42
Action: calculate({'operation': 'multiply', 'a': 42, 'b': 3})
Observation: 126
Final: 结果是126。
```

Reason 是模型的工具选择或终止决策，不要求模型输出内部思维链。循环最多运行 8 轮，避免无限调用。工具仅允许加法和乘法，不使用 eval。

## 测试

```powershell
python -m unittest -v
```

测试通过模拟模型响应验证两轮工具调用和观察结果反馈，不需要 API Key，不发出网络请求。
