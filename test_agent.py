import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import Tool
from langgraph.graph import END, StateGraph
from typing import TypedDict, List

# 加载环境变量配置
# 优先级：.env.local > .env > 系统环境变量
load_dotenv('.env.local', override=True)
load_dotenv('.env', override=False)

from tools import get_weather, send_email

class AgentState(TypedDict):
    messages: List

def create_agent():
    # 从环境变量读取配置，支持动态配置
    model_name = os.getenv("OPENAI_MODEL", "gpt-4")
    temperature = float(os.getenv("TEMPERATURE", 0))
    
    llm = ChatOpenAI(model=model_name, temperature=temperature)

    tools = [
        Tool(
            name="get_weather",
            func=get_weather,
            description="查询指定城市的天气信息。输入参数是城市名称（中文或英文），例如：'北京' 或 'Beijing'"
        ),
        Tool(
            name="send_email",
            func=send_email,
            description="发送邮件。输入参数是收件人邮箱地址、邮件主题和邮件正文，用逗号分隔，例如：'example@email.com,会议通知,明天下午3点开会'"
        )
    ]

    llm_with_tools = llm.bind_tools(tools)

    def call_agent(state):
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": messages + [response]}

    def execute_tools(state):
        messages = state["messages"]
        last_message = messages[-1]
        
        tool_calls = last_message.tool_calls
        if not tool_calls:
            return {"messages": messages}
        
        for tool_call in tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            tool = next((t for t in tools if t.name == tool_name), None)
            if tool:
                if isinstance(tool_args, dict) and len(tool_args) > 0:
                    result = tool.func(*tool_args.values())
                else:
                    result = tool.func(str(tool_args))
            else:
                result = f"工具 {tool_name} 未找到"
            
            messages.append({"role": "tool", "name": tool_name, "content": result})
        
        return {"messages": messages}

    def should_continue(state):
        messages = state["messages"]
        last_message = messages[-1]
        
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return "execute_tools"
        return END

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_agent)
    workflow.add_node("execute_tools", execute_tools)
    
    workflow.set_entry_point("agent")
    workflow.add_edge("execute_tools", "agent")
    workflow.add_conditional_edges("agent", should_continue)
    
    return workflow.compile()

def test_agent():
    app = create_agent()
    
    print("=== 测试天气查询功能 ===")
    try:
        result = app.invoke({"messages": [{"role": "user", "content": "北京今天天气怎么样？"}]})
        last_message = result["messages"][-1]
        print(f"助手：{last_message.content}")
    except Exception as e:
        print(f"错误：{str(e)}")
    
    print("\n=== 测试邮件发送功能 ===")
    try:
        result = app.invoke({"messages": [{"role": "user", "content": "给 test@example.com 发送邮件，主题是测试，内容是这是一封测试邮件"}]})
        last_message = result["messages"][-1]
        print(f"助手：{last_message.content}")
    except Exception as e:
        print(f"错误：{str(e)}")

if __name__ == "__main__":
    test_agent()