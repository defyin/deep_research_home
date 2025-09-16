#!/usr/bin/env python3
"""
兼容性测试脚本
功能：测试使用转发节点和gpt-3.5-turbo模型的兼容性
创建时间：2025-01-15
依赖说明：需要安装项目依赖，配置API密钥
"""

import os
import asyncio
import uuid
from langgraph.checkpoint.memory import MemorySaver
from open_deep_research.deep_researcher import deep_researcher_builder

# 设置环境变量 - 使用转发节点配置
os.environ["OPENAI_API_BASE"] = 'https://xiaoai.plus/v1'  # 设置API转发地址
os.environ["OPENAI_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE'  # 设置API密钥
os.environ["TAVILY_API_KEY"] = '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'  # 设置Tavily搜索API密钥

# 禁用langsmith等付费服务
os.environ["LANGCHAIN_TRACING_V2"] = "false"  # 禁用LangSmith追踪
os.environ["LANGSMITH_API_KEY"] = ""  # 清空LangSmith API密钥

async def test_research_compatibility():
    """
    测试研究框架的兼容性
    使用gpt-3.5-turbo模型进行简单的研究任务
    """
    print("🔧 开始兼容性测试...")
    print(f"📡 API Base: {os.environ.get('OPENAI_API_BASE')}")  # 打印API地址
    print(f"🔑 API Key: {os.environ.get('OPENAI_API_KEY')[:20]}...")  # 打印API密钥前20位
    print(f"🔍 Tavily Key: {os.environ.get('TAVILY_API_KEY')[:20]}...")  # 打印Tavily密钥前20位
    
    try:
        # 构建研究图
        graph = deep_researcher_builder.compile(checkpointer=MemorySaver())  # 编译研究图
        
        # 配置参数 - 全部使用gpt-3.5-turbo
        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4()),  # 生成唯一线程ID
                "max_structured_output_retries": 2,  # 减少重试次数以节省成本
                "allow_clarification": False,  # 禁用澄清问题以简化测试
                "max_concurrent_research_units": 2,  # 减少并发数以节省成本
                "search_api": "tavily",  # 使用Tavily搜索
                "max_researcher_iterations": 2,  # 减少迭代次数
                "max_react_tool_calls": 3,  # 减少工具调用次数
                # 所有模型都使用gpt-3.5-turbo
                "summarization_model": "openai:gpt-3.5-turbo",  # 摘要模型
                "summarization_model_max_tokens": 2048,  # 摘要模型最大token数
                "research_model": "openai:gpt-3.5-turbo",  # 研究模型
                "research_model_max_tokens": 2048,  # 研究模型最大token数
                "compression_model": "openai:gpt-3.5-turbo",  # 压缩模型
                "compression_model_max_tokens": 2048,  # 压缩模型最大token数
                "final_report_model": "openai:gpt-3.5-turbo",  # 最终报告模型
                "final_report_model_max_tokens": 2048,  # 最终报告模型最大token数
            }
        }
        
        print("🚀 开始执行研究任务...")
        
        # 执行简单的研究任务
        test_query = "人工智能在教育领域的最新应用趋势"  # 测试查询
        
        final_state = await graph.ainvoke(
            {"messages": [{"role": "user", "content": test_query}]},  # 输入消息
            config
        )
        
        print("✅ 研究任务完成!")
        print(f"📊 最终状态键: {list(final_state.keys())}")  # 打印最终状态的键
        
        # 检查是否有研究简报
        if "research_brief" in final_state:
            print(f"📋 研究简报: {final_state['research_brief'][:200]}...")  # 打印研究简报前200字符
        
        # 检查是否有最终消息
        if "messages" in final_state and final_state["messages"]:
            last_message = final_state["messages"][-1]  # 获取最后一条消息
            if hasattr(last_message, 'content'):
                content = last_message.content[:500]  # 获取消息内容前500字符
                print(f"💬 最终回复: {content}...")
                
                # 保存结果到examples文件夹
                output_file = "examples/compatibility_test_output.md"  # 输出文件路径
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(f"# 兼容性测试结果\n\n")  # 写入标题
                    f.write(f"**测试查询**: {test_query}\n\n")  # 写入测试查询
                    f.write(f"**API配置**: {os.environ.get('OPENAI_API_BASE')}\n\n")  # 写入API配置
                    f.write(f"**使用模型**: gpt-3.5-turbo\n\n")  # 写入使用的模型
                    f.write(f"**研究结果**:\n\n{last_message.content}\n")  # 写入研究结果
                
                print(f"📁 结果已保存到: {output_file}")
        
        return True  # 返回成功
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")  # 打印错误信息
        print(f"🔍 错误类型: {type(e).__name__}")  # 打印错误类型
        return False  # 返回失败

async def main():
    """主函数"""
    print("🧪 开始深度研究框架兼容性测试")
    print("=" * 50)
    
    success = await test_research_compatibility()  # 执行兼容性测试
    
    print("=" * 50)
    if success:
        print("🎉 兼容性测试通过！转发节点配置可以正常工作")
        print("✅ 可以使用指定的API转发地址和gpt-3.5-turbo模型")
        print("📝 建议：这种配置方式完全兼容，无需修改主逻辑代码")
    else:
        print("⚠️  兼容性测试失败，需要检查配置或网络连接")
        print("🔧 建议检查：API密钥、网络连接、转发节点状态")

if __name__ == "__main__":
    asyncio.run(main())  # 运行主函数
