from openai import OpenAI
import os


ALIYUN_API_KEY = "sk-change-me-to-your-secure-key"
ALIYUN_API_URL = "http://localhost:3000/v1/chat/completions"

client = OpenAI(
    api_key = ALIYUN_API_KEY,
    base_url = ALIYUN_API_URL)

class AgentBrain:

    def __init__(self, model="deepseek"):
        self.model = model

    def set_model(self, model):
        self.model = model
        return f"模型已切换为: {model}"

    def think(self, prompt):
        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=500
            )
            reasoning = response.choices[0].message.content
            return reasoning.strip()
        except Exception as e:
            return f"思考过程出错: {e}"

if __name__ == "__main__":
    brain = AgentBrain()
    test_prompt = "你好，请简单介绍一下你自己。"
    print("测试提问：", test_prompt)
    print("大脑回复：", brain.think(test_prompt))