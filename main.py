#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
LangChain Agent 开发示例 - 天气查询与邮件发送助手

这个示例展示了如何使用 LangChain 和 LangGraph 构建一个具备工具调用能力的智能 Agent。

核心概念：
1. Agent（智能代理）：能够理解用户意图并决定是否需要调用工具
2. Tool（工具）：Agent 可以调用的外部功能（天气查询、邮件发送）
3. Workflow（工作流）：定义 Agent 和工具之间的执行流程
4. State（状态）：在工作流中传递的数据（消息历史）

工作流程：
1. 用户输入问题
2. Agent 决定是否需要调用工具
3. 如果需要调用工具，执行工具并获取结果
4. Agent 根据工具结果给出最终回答
"""

# 导入必要的依赖库
import os
from dotenv import load_dotenv  # 加载环境变量
from langchain_openai import ChatOpenAI  # OpenAI 语言模型集成
from langchain_core.prompts import ChatPromptTemplate  # 提示词模板
from langchain_core.tools import Tool  # 工具定义类
from langchain_core.output_parsers.openai_tools import JsonOutputToolsParser  # 工具调用解析器
from langgraph.graph import END, StateGraph  # 工作流图
from typing import TypedDict, List  # 类型提示

# 加载环境变量配置
# 优先级：.env.local > .env > 系统环境变量
# .env.local 包含本地开发环境的敏感配置（不提交到版本控制）
# .env 包含默认配置（可以提交到版本控制）
load_dotenv('.env.local', override=True)
load_dotenv('.env', override=False)

# 导入自定义工具函数
from tools import get_weather, send_email


class AgentState(TypedDict):
    """
    Agent 状态定义 - 用于在工作流节点之间传递数据
    
    TypedDict 是 Python 3.8+ 的类型提示，用于定义字典的键和对应的值类型
    
    参数说明：
    - messages: 消息历史列表，包含用户输入、Agent 回复、工具调用结果等
    """
    messages: List


def create_agent():
    """
    创建具备工具调用能力的智能 Agent
    
    返回值：编译后的工作流应用（可直接调用）
    """
    # 1. 初始化大语言模型（LLM）
    # 从环境变量读取配置，支持动态配置
    model_name = os.getenv("OPENAI_MODEL", "gpt-4")
    temperature = float(os.getenv("TEMPERATURE", 0))
    
    llm = ChatOpenAI(model=model_name, temperature=temperature)

    # 2. 定义 Agent 可以使用的工具列表
    # Tool 类需要三个参数：
    # - name: 工具名称（用于标识）
    # - func: 工具对应的函数
    # - description: 工具描述（告诉 LLM 该工具的作用和使用方法）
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

    # 3. 将工具绑定到 LLM
    # bind_tools() 会自动生成工具调用格式的提示词，让 LLM 知道如何调用这些工具
    llm_with_tools = llm.bind_tools(tools)

    # 4. 定义工作流节点 - Agent 节点
    # 这个节点负责调用 LLM 并决定是否调用工具
    def call_agent(state):
        """
        Agent 核心逻辑节点
        
        参数：
        - state: 当前状态，包含消息历史
        
        返回：
        - 更新后的状态，添加 LLM 的响应
        """
        # 获取消息历史
        messages = state["messages"]
        
        # 调用 LLM，获取响应
        # LLM 会根据消息内容决定是直接回答还是调用工具
        response = llm_with_tools.invoke(messages)
        
        # 将响应添加到消息历史中
        return {"messages": messages + [response]}

    # 5. 定义工作流节点 - 工具执行节点
    # 这个节点负责执行 Agent 决定调用的工具
    def execute_tools(state):
        """
        工具执行节点
        
        参数：
        - state: 当前状态，包含消息历史
        
        返回：
        - 更新后的状态，添加工具执行结果
        """
        messages = state["messages"]
        # 获取最后一条消息（应该是 Agent 的响应）
        last_message = messages[-1]
        
        # 检查是否有工具调用请求
        tool_calls = last_message.tool_calls
        if not tool_calls:
            # 如果没有工具调用，直接返回当前状态
            return {"messages": messages}
        
        # 遍历所有工具调用请求
        for tool_call in tool_calls:
            # 获取工具名称和参数
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]
            
            # 根据工具名称查找对应的工具函数
            tool = next((t for t in tools if t.name == tool_name), None)
            
            if tool:
                # 调用工具函数
                # 处理两种参数格式：字典形式和简单字符串形式
                if isinstance(tool_args, dict) and len(tool_args) > 0:
                    result = tool.func(*tool_args.values())
                else:
                    result = tool.func(str(tool_args))
            else:
                result = f"工具 {tool_name} 未找到"
            
            # 将工具执行结果添加到消息历史中
            # 格式为工具消息，包含工具名称和执行结果
            messages.append({"role": "tool", "name": tool_name, "content": result})
        
        return {"messages": messages}

    # 6. 定义条件判断函数 - 决定工作流走向
    def should_continue(state):
        """
        条件判断函数 - 决定下一步执行哪个节点
        
        参数：
        - state: 当前状态
        
        返回：
        - "execute_tools": 需要执行工具
        - END: 结束工作流（直接回答用户）
        """
        messages = state["messages"]
        last_message = messages[-1]
        
        # 检查 LLM 响应中是否包含工具调用
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            # 如果有工具调用，执行工具节点
            return "execute_tools"
        
        # 如果没有工具调用，结束工作流
        return END

    # 7. 构建工作流图
    # StateGraph 是 LangGraph 的核心组件，用于定义节点和边
    workflow = StateGraph(AgentState)
    
    # 添加节点到工作流
    workflow.add_node("agent", call_agent)       # Agent 思考节点
    workflow.add_node("execute_tools", execute_tools)  # 工具执行节点
    
    # 设置工作流入口点（从哪个节点开始）
    workflow.set_entry_point("agent")
    
    # 添加边（定义节点之间的连接关系）
    # 工具执行完成后，回到 Agent 节点进行总结
    workflow.add_edge("execute_tools", "agent")
    
    # 添加条件边（根据条件决定下一步）
    # Agent 节点执行后，根据 should_continue 的返回值决定走向
    workflow.add_conditional_edges("agent", should_continue)
    
    # 编译工作流，生成可执行的应用
    return workflow.compile()


def main():
    """
    主函数 - 启动 Agent 交互界面
    """
    # 创建 Agent 工作流
    app = create_agent()
    
    # 欢迎信息
    print("🤖 你好！我是你的智能助手，可以帮你查询天气和发送邮件。")
    print("请输入你的请求（输入 'exit' 或 'quit' 退出）：")
    
    # 交互循环
    while True:
        # 获取用户输入
        user_input = input("\n你：")
        
        # 检查是否退出
        if user_input.lower() in ['exit', 'quit', '退出']:
            print("👋 再见！")
            break
        
        try:
            # 调用 Agent 处理用户请求
            # 传入初始状态：包含用户输入的消息
            result = app.invoke({"messages": [{"role": "user", "content": user_input}]})
            
            # 获取最后一条消息（Agent 的最终回复）
            last_message = result["messages"][-1]
            
            # 输出回复
            print(f"\n🤖 助手：{last_message.content}")
        
        except Exception as e:
            # 处理异常
            print(f"\n❌ 发生错误：{str(e)}")


# 程序入口
if __name__ == "__main__":
    main()
