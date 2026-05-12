import json
import os
from datetime import datetime

class AgentMemory:
    def __init__(self, memory_file="memory_store.json", brain=None):
        self.memory_file = memory_file
        self.brain = brain
        self.short_term = []
        self.long_term = []
        self.compressed_summary = ""
        self._load()

    def set_brain(self, brain):
        self.brain = brain

    def _load(self):
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.short_term = data.get("short_term", [])
                self.long_term = data.get("long_term", [])
                self.compressed_summary = data.get("compressed_summary", "")
            except:
                pass

    def _save(self):
        data = {
            "short_term": self.short_term,
            "long_term": self.long_term,
            "compressed_summary": self.compressed_summary
        }
        with open(self.memory_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_conversation(self, user_msg, agent_msg):
        entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "user": user_msg,
            "agent": agent_msg
        }
        self.short_term.append(entry)
        self._save()

    def add_long_term(self, key, value):
        self.long_term.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "key": key,
            "value": value
        })
        self._save()

    def get_context(self, max_turns=5):
        context = ""

        if self.compressed_summary:
            context += f"[历史摘要] {self.compressed_summary}\n\n"

        recent = self.short_term[-max_turns:] if self.short_term else []
        for entry in recent:
            context += f"[{entry['timestamp']}] 用户: {entry['user']}\n"
            context += f"[{entry['timestamp']}] 助手: {entry['agent']}\n"
        return context

    def get_user_info(self):
        return {}

    def clear_short_term(self):
        self.short_term = []
        self._save()

    def needs_compression(self, threshold=20):
        return len(self.short_term) > threshold

    def compress_context(self):
        if not self.brain or not self.short_term:
            return "压缩失败：无brain或无对话历史"

        all_conversations = ""
        for entry in self.short_term:
            all_conversations += f"用户: {entry['user']}\n助手: {entry['agent']}\n"

        compress_prompt = f"""
请将以下对话历史压缩成一个简洁的摘要，保留关键信息和用户偏好，不超过200字：

{all_conversations}

摘要格式：
- 用户主要话题：
- 关键结论：
- 用户偏好：
"""

        self.compressed_summary = self.brain.think(compress_prompt)

        keep_recent = 3
        self.short_term = self.short_term[-keep_recent:] if len(self.short_term) > keep_recent else self.short_term

        self._save()
        return f"已压缩 {len(self.short_term)} 轮对话\n摘要：{self.compressed_summary}"

    def get_memory_summary(self):
        return {
            "对话轮数": len(self.short_term),
            "长期记忆条数": len(self.long_term),
            "压缩摘要": self.compressed_summary[:100] + "..." if len(self.compressed_summary) > 100 else self.compressed_summary
        }

if __name__ == "__main__":
    mem = AgentMemory()
    mem.add_conversation("你好", "你好！")
    print("记忆摘要:", mem.get_memory_summary())