import gradio as gr
from gradio import ChatMessage
from agent import SimpleAgent

agent = SimpleAgent()

AVAILABLE_MODELS = ["deepseek", "deepseek-thinking-search", "deepseek-expert", "deepseek-thinking-search-expert"]

def chat_with_agent(message, history):
    response = agent.run(message)
    history.append(ChatMessage(role="user", content=message))
    history.append(ChatMessage(role="assistant", content=response))
    return history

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

with gr.Blocks(title="AI 智能体助手") as app:
    gr.Markdown("# AI 智能体助手")
    gr.Markdown("智能对话助手，支持记忆压缩和模型切换功能。")

    with gr.Row():
        model_dropdown = gr.Dropdown(
            choices=AVAILABLE_MODELS,
            value=get_current_model(),
            label="选择模型"
        )
        model_switch_btn = gr.Button("切换模型")

    model_status = gr.Textbox(label="模型状态", interactive=False, value=f"当前模型: {get_current_model()}")

    chatbot = gr.Chatbot(height=400)
    msg = gr.Textbox(placeholder="输入你的问题...", label="输入")

    with gr.Row():
        submit_btn = gr.Button("发送", variant="primary")
        compress_btn = gr.Button("压缩记忆")
        memory_btn = gr.Button("查看记忆")
        clear_btn = gr.Button("清空记忆")

    memory_output = gr.TextArea(label="记忆信息", interactive=False)

    model_switch_btn.click(switch_model, [model_dropdown], [model_status])
    msg.submit(chat_with_agent, [msg, chatbot], [chatbot])
    submit_btn.click(chat_with_agent, [msg, chatbot], [chatbot])
    compress_btn.click(compress_memory, None, memory_output)
    memory_btn.click(show_memory_info, None, memory_output)
    clear_btn.click(clear_memory, None, [chatbot, memory_output])

if __name__ == "__main__":
    app.launch()