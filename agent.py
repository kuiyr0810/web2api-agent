from brain import AgentBrain
from memory import AgentMemory
from tools import AgentTools
import json
import re

class SimpleAgent:
    def __init__(self):
        self.brain = AgentBrain()
        self.memory = AgentMemory()
        self.memory.set_brain(self.brain)
        self.tools = AgentTools
        self.enable_tools = True  # 工具调用开关

        self.tool_definitions = """
可用工具列表：
1. calculate - 数学计算，参数: expression (数学表达式)
2. get_time - 获取当前时间，无需参数
3. show_image - 显示图片，参数: keyword (风景/动物/美食/旅行/城市)
4. make_schedule - 制定计划，参数: steps (步骤列表)

工具选择格式（JSON）：
{"tool": "工具名", "params": {"参数名": "参数值"}}
如果不需要工具，返回：{"tool": "none"}
"""

    def run(self, user_task):
        print("=" * 50)
        print(f"[用户输入] {user_task}")

        if self.memory.needs_compression():
            print("[系统] 触发记忆压缩...")
            self.memory.compress_context()

        memory_context = self.memory.get_context()

        # 根据开关决定是否进行工具判断
        if self.enable_tools:
            tool_decision = self._let_llm_choose_tool(user_task, memory_context)

            if tool_decision["tool"] != "none":
                tool_result = self._execute_tool(tool_decision)
                print(f"[工具调用] {tool_decision['tool']} -> {tool_result}")

                prompt = f"""
对话历史摘要：
{memory_context}

用户问题：{user_task}
工具执行结果：{tool_result}

请根据工具结果，用自然友好的语言回答用户。
"""
            else:
                print("[系统] LLM决定不调用工具，直接回答")
                prompt = f"""
对话历史摘要：
{memory_context}

用户问题：{user_task}

请直接回答用户的问题，语言自然友好。
"""
        else:
            print("[系统] 工具调用已关闭，直接回答")
            prompt = f"""
对话历史摘要：
{memory_context}

用户问题：{user_task}

请直接回答用户的问题，语言自然友好。
"""

        print("[LLM] 正在生成最终回复...")
        response = self.brain.think(prompt)
        print(f"[助手回复] {response[:100]}..." if len(response) > 100 else f"[助手回复] {response}")
        print("=" * 50)

        self.memory.add_conversation(user_task, response)
        return response

    def _let_llm_choose_tool(self, user_task, memory_context):
        decision_prompt = self.tool_definitions + f"""

对话历史摘要：
{memory_context}

用户当前问题：{user_task}

请分析用户问题，判断是否需要使用工具。
如果需要，选择合适的工具并提供参数。
只需要返回JSON格式，不要有其他内容。
"""

        decision_response = self.brain.think(decision_prompt)
        print(f"[LLM工具决策] {decision_response}")

        try:
            json_match = re.search(r'\{.*\}', decision_response, re.DOTALL)
            if json_match:
                decision = json.loads(json_match.group())
                return decision
        except json.JSONDecodeError:
            print("[系统] JSON解析失败，默认不调用工具")

        return {"tool": "none"}

    def _execute_tool(self, decision):
        tool_name = decision.get("tool")
        params = decision.get("params", {})

        if tool_name == "calculate":
            return self.tools.calculate(params.get("expression", ""))
        elif tool_name == "get_time":
            return self.tools.get_current_time()
        elif tool_name == "show_image":
            return self.tools.show_image(params.get("keyword", "随机"))
        elif tool_name == "make_schedule":
            steps = params.get("steps", ["步骤1", "步骤2"])
            return self.tools.make_schedule(steps)
        else:
            return f"[错误] 未知工具: {tool_name}"

    def compress_now(self):
        return self.memory.compress_context()

    def switch_model(self, model_name):
        return self.brain.set_model(model_name)

    def get_current_model(self):
        return self.brain.model

    def toggle_tools(self):
        self.enable_tools = not self.enable_tools
        status = "开启" if self.enable_tools else "关闭"
        return f"工具调用已{status}"

    def is_tools_enabled(self):
        return self.enable_tools

if __name__ == "__main__":
    agent = SimpleAgent()
    print(agent.run("帮我算一下 15 乘以 8 是多少"))