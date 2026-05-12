import gradio as gr
from gradio import ChatMessage
from agent import SimpleAgent
import threading

agent = SimpleAgent()

AVAILABLE_MODELS = ["deepseek", "deepseek-thinking-search", "deepseek-expert", "deepseek-thinking-search-expert"]

# 新粗野主义风格 CSS
CSS = """
.gradio-container {
    background: #FFF5E1 !important;
    font-family: 'Arial Black', 'Segoe UI', sans-serif !important;
}
#chatbot {
    background: #ffffff !important;
    border: 3px solid #000 !important;
    border-radius: 0 !important;
    box-shadow: 6px 6px 0 #000 !important;
}
.message.user {
    background: #FFE135 !important;
    border: 2px solid #000 !important;
    border-radius: 0 !important;
    box-shadow: 3px 3px 0 #000 !important;
}
.message.assistant {
    background: #4ECDC4 !important;
    border: 2px solid #000 !important;
    border-radius: 0 !important;
    box-shadow: 3px 3px 0 #000 !important;
    color: #000 !important;
}
.primary-btn {
    background: #FF6B6B !important;
    border: 3px solid #000 !important;
    border-radius: 0 !important;
    color: #000 !important;
    font-weight: 900 !important;
    box-shadow: 4px 4px 0 #000 !important;
    transition: all 0.1s !important;
}
.primary-btn:hover {
    background: #FF6B6B !important;
    box-shadow: 2px 2px 0 #000 !important;
    transform: translate(2px, 2px) !important;
}
.primary-btn:active {
    box-shadow: none !important;
    transform: translate(4px, 4px) !important;
}
.secondary-btn {
    background: #FFE135 !important;
    border: 3px solid #000 !important;
    border-radius: 0 !important;
    color: #000 !important;
    font-weight: 700 !important;
    box-shadow: 4px 4px 0 #000 !important;
    transition: all 0.1s !important;
}
.secondary-btn:hover {
    box-shadow: 2px 2px 0 #000 !important;
    transform: translate(2px, 2px) !important;
}
.secondary-btn:active {
    box-shadow: none !important;
    transform: translate(4px, 4px) !important;
}
.input-box {
    border: 3px solid #000 !important;
    border-radius: 0 !important;
    background: #ffffff !important;
    box-shadow: 4px 4px 0 #000 !important;
}
.input-box:focus {
    border-color: #000 !important;
    box-shadow: 2px 2px 0 #000 !important;
}
.model-box {
    border: 3px solid #000 !important;
    border-radius: 0 !important;
    background: #ffffff !important;
    box-shadow: 4px 4px 0 #000 !important;
}
.status-box {
    background: #ffffff !important;
    border: 2px solid #000 !important;
    border-radius: 0 !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    color: #000 !important;
    box-shadow: 3px 3px 0 #000 !important;
}
.title-text {
    color: #000 !important;
    font-weight: 900 !important;
    font-size: 28px !important;
    text-shadow: 3px 3px 0 #FFE135 !important;
    margin-bottom: 4px !important;
}
.subtitle-text {
    color: #000 !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    margin-bottom: 20px !important;
}
"""

def chat_with_agent(message, history):
    # 先显示用户消息，清空输入框
    temp_history = history + [ChatMessage(role="user", content=message)]
    yield temp_history, ""

    # 后台获取回复
    result_container = {"response": None, "done": False}

    def get_response():
        result_container["response"] = agent.run(message)
        result_container["done"] = True

    thread = threading.Thread(target=get_response)
    thread.start()

    # 等待动画（在API调用期间持续显示）
    dots = 0
    while not result_container["done"]:
        dots = (dots % 3) + 1
        waiting_history = history + [
            ChatMessage(role="user", content=message),
            ChatMessage(role="assistant", content=f"思考中{'.' * dots}")
        ]
        yield waiting_history, ""
        thread.join(timeout=0.3)

    # 显示最终回复
    final_history = history + [
        ChatMessage(role="user", content=message),
        ChatMessage(role="assistant", content=result_container["response"])
    ]
    yield final_history, ""

def show_memory_info():
    info = agent.memory.get_memory_summary()
    return f"对话轮数: {info['对话轮数']}\n压缩摘要: {info['压缩摘要']}"

def compress_memory():
    result = agent.compress_now()
    return result

def clear_memory():
    agent.memory.clear_short_term()
    return [], "记忆已清空"

def switch_model(model_name):
    result = agent.switch_model(model_name)
    print(f"[系统] {result}")
    return result

def get_current_model():
    return agent.get_current_model()

def toggle_tools():
    result = agent.toggle_tools()
    return result, gr.update(value="开启工具" if agent.is_tools_enabled() else "关闭工具")

def get_tools_status():
    return "开启工具" if agent.is_tools_enabled() else "关闭工具"

with gr.Blocks(title="web2api-agent") as app:
    gr.Markdown("# web2api-agent", elem_classes=["title-text"])
    gr.Markdown("基于开源Web界面转API打造的智能Agent", elem_classes=["subtitle-text"])

    with gr.Row():
        model_dropdown = gr.Dropdown(
            choices=AVAILABLE_MODELS,
            value=get_current_model(),
            label="模型",
            elem_classes=["model-box"]
        )
        model_switch_btn = gr.Button("切换", elem_classes=["secondary-btn"])

    model_status = gr.Textbox(
        label="",
        interactive=False,
        value=f"当前: {get_current_model()}",
        elem_classes=["status-box"]
    )

    tools_btn = gr.Button(get_tools_status(), elem_classes=["secondary-btn"])

    chatbot = gr.Chatbot(height=450, elem_id="chatbot", show_label=False)

    with gr.Row():
        msg = gr.Textbox(
            placeholder="输入问题...",
            show_label=False,
            elem_classes=["input-box"],
            scale=4
        )
        submit_btn = gr.Button("发送", variant="primary", elem_classes=["primary-btn"], scale=1)

    with gr.Row():
        memory_btn = gr.Button("记忆状态", elem_classes=["secondary-btn"])
        compress_btn = gr.Button("压缩记忆", elem_classes=["secondary-btn"])
        clear_btn = gr.Button("清空对话", elem_classes=["secondary-btn"])

    memory_output = gr.TextArea(
        label="",
        interactive=False,
        elem_classes=["status-box"],
        visible=False
    )

    model_switch_btn.click(switch_model, [model_dropdown], [model_status])
    tools_btn.click(toggle_tools, None, [memory_output, tools_btn])
    msg.submit(chat_with_agent, [msg, chatbot], [chatbot, msg])
    submit_btn.click(chat_with_agent, [msg, chatbot], [chatbot, msg])

    # 记忆按钮交互
    def toggle_memory():
        info = show_memory_info()
        return gr.update(value=info, visible=True)

    memory_btn.click(toggle_memory, None, memory_output)
    compress_btn.click(compress_memory, None, memory_output)
    clear_btn.click(clear_memory, None, [chatbot, memory_output])

if __name__ == "__main__":
    app.launch(css=CSS)