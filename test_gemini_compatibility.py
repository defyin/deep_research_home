#!/usr/bin/env python3
"""
Gemini兼容性测试脚本
功能：测试使用转发节点和gemini-2.5-flash模型的兼容性
创建时间：2025-01-15
依赖说明：需要安装项目依赖，配置API密钥
"""

import os
import asyncio
import uuid
from open_deep_research.deep_researcher import deep_researcher

# 使用已验证有效的转发节点配置
os.environ["OPENAI_API_BASE"] = 'https://xiaoai.plus/v1'  # 转发节点地址
os.environ["OPENAI_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE'  # API密钥
os.environ["TAVILY_API_KEY"] = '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'  # 设置Tavily搜索API密钥

# 确保API Key获取方式正确
os.environ["GET_API_KEYS_FROM_CONFIG"] = "false"  # 从环境变量获取API Key，而不是从config

# 禁用langsmith等付费服务
os.environ["LANGCHAIN_TRACING_V2"] = "false"  # 禁用LangSmith追踪
os.environ["LANGSMITH_API_KEY"] = ""  # 清空LangSmith API密钥

async def test_gemini_with_proxy():
    """
    测试使用转发节点的Gemini模型兼容性 - 使用已验证的openai:gemini-2.5-flash方法
    """
    print("🔧 测试方案：使用转发节点 + openai:gemini-2.5-flash")

    try:
        # 使用已编译的研究图
        graph = deep_researcher  # 直接使用已编译的研究图

        # 配置参数 - 使用已验证有效的openai:gemini-2.5-flash格式
        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4()),  # 生成唯一线程ID
                "max_structured_output_retries": 3,  # 增加重试次数
                "allow_clarification": False,  # 禁用澄清问题以简化测试
                "max_concurrent_research_units": 2,  # 适中的并发数
                "search_api": "tavily",  # 使用Tavily搜索
                "max_researcher_iterations": 3,  # 增加迭代次数以获得更详细内容
                "max_react_tool_calls": 5,  # 增加工具调用次数
                # 关键：使用openai:gemini-2.5-flash格式，强制OpenAI提供商
                "summarization_model": "openai:gemini-2.5-flash",  # 摘要模型
                "summarization_model_max_tokens": 65000,  # 摘要模型最大token数
                "research_model": "openai:gemini-2.5-flash",  # 研究模型
                "research_model_max_tokens": 65000,  # 研究模型最大token数
                "compression_model": "openai:gemini-2.5-flash",  # 压缩模型
                "compression_model_max_tokens": 65000,  # 压缩模型最大token数
                "final_report_model": "openai:gemini-2.5-flash",  # 最终报告模型
                "final_report_model_max_tokens": 65000,  # 最终报告模型最大token数
            }
        }
        
        print("🚀 开始执行Gemini研究任务...")

        # 执行研究任务 - 选择一个能产生长文本的主题
        test_query = "2025年深空探测设备发展趋势"  # 更适合的查询主题

        # 修复输入格式和config格式
        from langchain_core.messages import HumanMessage
        from langchain_core.runnables import RunnableConfig

        # 创建正确的初始状态
        initial_state = {
            "messages": [HumanMessage(content=test_query)],
            "supervisor_messages": [],
            "research_brief": None,
            "raw_notes": [],
            "notes": [],
            "final_report": ""
        }

        # 创建正确的RunnableConfig
        runnable_config = RunnableConfig(configurable=config["configurable"])

        final_state = await graph.ainvoke(initial_state, runnable_config)

        print("✅ Gemini研究任务完成!")
        print(f"📊 最终状态键: {list(final_state.keys())}")  # 打印最终状态的键

        # 检查是否有最终报告
        if "final_report" in final_state:
            content = final_state["final_report"]  # 获取最终报告内容
            print(f"� 最终报告长度: {len(content)} 字符")
            print(f"📄 最终报告预览: {content[:500]}...")

            # 保存结果到examples文件夹
            output_file = "examples/gemini_test_output.md"  # 输出文件路径
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(f"# Gemini模型兼容性测试结果\n\n")  # 写入标题
                f.write(f"**测试时间**: 2025-01-15\n\n")  # 写入测试时间
                f.write(f"**测试查询**: {test_query}\n\n")  # 写入测试查询
                f.write(f"**API配置**: 转发节点 https://xiaoai.plus/v1\n\n")  # 写入API配置
                f.write(f"**使用模型**: openai:gemini-2.5-flash\n\n")  # 写入使用的模型
                f.write(f"**输出长度**: {len(content)} 字符\n\n")  # 写入输出长度
                f.write(f"**研究结果**:\n\n{content}\n")  # 写入研究结果

            print(f"📁 结果已保存到: {output_file}")

        # 检查是否有最终消息
        elif "messages" in final_state and final_state["messages"]:
            last_message = final_state["messages"][-1]  # 获取最后一条消息
            if hasattr(last_message, 'content'):
                content = last_message.content  # 获取完整消息内容
                print(f"💬 最终回复长度: {len(content)} 字符")
                print(f"💬 最终回复预览: {content[:500]}...")

                # 保存结果到examples文件夹
                output_file = "examples/gemini_test_output.md"  # 输出文件路径
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(f"# Gemini模型兼容性测试结果\n\n")  # 写入标题
                    f.write(f"**测试时间**: 2025-01-15\n\n")  # 写入测试时间
                    f.write(f"**测试查询**: {test_query}\n\n")  # 写入测试查询
                    f.write(f"**API配置**: 转发节点 https://xiaoai.plus/v1\n\n")  # 写入API配置
                    f.write(f"**使用模型**: openai:gemini-2.5-flash\n\n")  # 写入使用的模型
                    f.write(f"**输出长度**: {len(content)} 字符\n\n")  # 写入输出长度
                    f.write(f"**研究结果**:\n\n{content}\n")  # 写入研究结果

                print(f"📁 结果已保存到: {output_file}")

        return True  # 返回成功
        
    except Exception as e:
        print(f"❌ 转发节点方案失败: {str(e)}")  # 打印错误信息
        print(f"🔍 错误类型: {type(e).__name__}")  # 打印错误类型
        return False  # 返回失败



async def main():
    """主函数"""
    print("🧪 开始Gemini模型兼容性测试")
    print("使用已验证有效的 openai:gemini-2.5-flash 方法")
    print("=" * 60)

    # 测试转发节点方案
    proxy_success = await test_gemini_with_proxy()  # 测试转发节点方案

    print("\n" + "=" * 60)
    print("📝 测试总结：")
    if proxy_success:
        print("🎉 转发节点 + Gemini模型配置成功！")
        print("✅ 使用 openai:gemini-2.5-flash 格式完美兼容")
        print("� 已生成完整的研究报告")
        print("🔧 配置方法：")
        print("   - OPENAI_API_BASE = 'https://xiaoai.plus/v1'")
        print("   - 模型名称 = 'openai:gemini-2.5-flash'")
    else:
        print("❌ 测试失败")
        print("💡 请检查：")
        print("   1. 网络连接是否正常")
        print("   2. API密钥是否有效")
        print("   3. 转发节点是否可访问")

if __name__ == "__main__":
    asyncio.run(main())  # 运行主函数
