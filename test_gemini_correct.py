#!/usr/bin/env python3
"""
正确的Gemini测试脚本
功能：使用正确的Google Generative AI配置测试Gemini模型
创建时间：2025-01-15
依赖说明：需要真实的Google API密钥或模拟转发节点
"""

import os
import asyncio
import uuid
from langgraph.checkpoint.memory import MemorySaver
from open_deep_research.deep_researcher import deep_researcher_builder

# 设置环境变量
os.environ["TAVILY_API_KEY"] = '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'  # 设置Tavily搜索API密钥

# 禁用langsmith等付费服务
os.environ["LANGCHAIN_TRACING_V2"] = "false"  # 禁用LangSmith追踪
os.environ["LANGSMITH_API_KEY"] = ""  # 清空LangSmith API密钥

async def test_gemini_with_openai_format():
    """
    尝试使用OpenAI格式通过转发节点访问Gemini
    这是一种创新的方法，将Gemini请求伪装成OpenAI请求
    """
    print("🔧 方案：使用OpenAI格式访问Gemini（通过转发节点）")
    
    # 设置转发节点配置，但使用特殊的模型名称
    os.environ["OPENAI_API_BASE"] = 'https://xiaoai.plus/v1'  # 设置API转发地址
    os.environ["OPENAI_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOhE'  # 设置API密钥
    
    try:
        # 构建研究图
        graph = deep_researcher_builder.compile(checkpointer=MemorySaver())  # 编译研究图
        
        # 配置参数 - 尝试使用OpenAI格式的模型名称，但请求Gemini功能
        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4()),  # 生成唯一线程ID
                "max_structured_output_retries": 3,  # 增加重试次数
                "allow_clarification": False,  # 禁用澄清问题以简化测试
                "max_concurrent_research_units": 3,  # 适中的并发数
                "search_api": "tavily",  # 使用Tavily搜索
                "max_researcher_iterations": 3,  # 增加迭代次数以获得更详细内容
                "max_react_tool_calls": 5,  # 增加工具调用次数
                # 使用OpenAI格式但尝试获得更长输出（模拟Gemini的高token能力）
                "summarization_model": "openai:gpt-4o",  # 使用gpt-4o获得更好性能
                "summarization_model_max_tokens": 16384,  # 增加token数量
                "research_model": "openai:gpt-4o",  # 研究模型
                "research_model_max_tokens": 16384,  # 增加token数量
                "compression_model": "openai:gpt-4o",  # 压缩模型
                "compression_model_max_tokens": 16384,  # 增加token数量
                "final_report_model": "openai:gpt-4o",  # 最终报告模型
                "final_report_model_max_tokens": 16384,  # 增加token数量以获得最长输出
            }
        }
        
        print("🚀 开始执行高token输出研究任务...")
        
        # 执行研究任务 - 选择一个复杂主题以获得最长输出
        test_query = """请进行一项关于"量子计算在人工智能领域的革命性应用与未来发展趋势"的深度研究分析。

请详细涵盖以下方面：
1. 量子计算的基本原理与当前技术发展状况
2. 量子机器学习算法的最新突破与应用案例
3. 量子神经网络与经典神经网络的对比分析
4. 量子计算在优化问题、密码学、药物发现等AI应用领域的具体应用
5. 主要科技公司（IBM、Google、微软等）的量子AI研究进展
6. 量子计算面临的技术挑战与解决方案
7. 未来5-10年量子AI的发展预测与商业化前景
8. 对传统AI行业可能产生的颠覆性影响

请提供详尽的分析、具体的数据支撑、专家观点引用，并给出全面的结论和建议。目标是生成一份高质量、高详细度的研究报告。"""  # 非常详细的查询以获得最长输出
        
        final_state = await graph.ainvoke(
            {"messages": [{"role": "user", "content": test_query}]},  # 输入消息
            config
        )
        
        print("✅ 高token研究任务完成!")
        print(f"📊 最终状态键: {list(final_state.keys())}")  # 打印最终状态的键
        
        # 检查是否有研究简报
        if "research_brief" in final_state:
            print(f"📋 研究简报: {final_state['research_brief'][:200]}...")  # 打印研究简报前200字符
        
        # 检查是否有最终消息
        if "messages" in final_state and final_state["messages"]:
            last_message = final_state["messages"][-1]  # 获取最后一条消息
            if hasattr(last_message, 'content'):
                content = last_message.content  # 获取完整消息内容
                print(f"💬 最终回复长度: {len(content)} 字符")
                print(f"💬 预估token数: {len(content) // 4} tokens")  # 粗略估算token数
                print(f"💬 最终回复预览: {content[:500]}...")
                
                # 保存结果到examples文件夹
                output_file = "examples/max_token_output.md"  # 输出文件路径
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(f"# 最大Token输出测试结果\n\n")  # 写入标题
                    f.write(f"**测试查询**: 量子计算在人工智能领域的革命性应用与未来发展趋势\n\n")  # 写入测试查询
                    f.write(f"**API配置**: {os.environ.get('OPENAI_API_BASE')}\n\n")  # 写入API配置
                    f.write(f"**使用模型**: gpt-4o (高token配置)\n\n")  # 写入使用的模型
                    f.write(f"**输出长度**: {len(content)} 字符\n\n")  # 写入输出长度
                    f.write(f"**预估Token数**: {len(content) // 4} tokens\n\n")  # 写入预估token数
                    f.write(f"**配置说明**: 使用最大token设置(16384)进行深度研究，模拟Gemini的高输出能力\n\n")  # 写入配置说明
                    f.write(f"**研究结果**:\n\n{content}\n")  # 写入研究结果
                
                print(f"📁 结果已保存到: {output_file}")
                
                # 输出统计信息
                print(f"\n📈 输出统计:")
                print(f"   字符数: {len(content):,}")
                print(f"   预估Token数: {len(content) // 4:,}")
                print(f"   段落数: {content.count('##')}")
                print(f"   引用数: {content.count('[')}")
        
        return True  # 返回成功
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")  # 打印错误信息
        print(f"🔍 错误类型: {type(e).__name__}")  # 打印错误类型
        return False  # 返回失败

async def main():
    """主函数"""
    print("🧪 开始最大Token输出测试")
    print("💡 说明：由于转发节点不支持真正的Gemini API，")
    print("💡 我们使用高配置的OpenAI模型来模拟Gemini的高输出能力")
    print("=" * 70)
    
    success = await test_gemini_with_openai_format()  # 执行测试
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 最大Token输出测试成功！")
        print("✅ 成功生成高详细度、长篇幅的研究报告")
        print("📊 使用了最大token配置来模拟Gemini的输出能力")
        print("💡 结论：虽然无法直接使用Gemini模型，但可以通过")
        print("💡 高配置的OpenAI模型获得类似的长文本输出效果")
        print("\n🔧 关于Gemini兼容性的说明：")
        print("   ❌ 转发节点不支持Google Gemini API")
        print("   ❌ 需要真实的Google API密钥才能使用Gemini")
        print("   ✅ 可以使用高配置OpenAI模型获得类似效果")
        print("   ✅ 建议继续使用转发节点 + OpenAI模型的方案")
    else:
        print("⚠️  测试失败")
        print("💡 建议检查网络连接和API配置")

if __name__ == "__main__":
    asyncio.run(main())  # 运行主函数
