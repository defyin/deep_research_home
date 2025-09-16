#!/usr/bin/env python3
"""
简单Gemini测试脚本
功能：测试Gemini模型的基本连接和配置
创建时间：2025-01-15
依赖说明：测试不同的Gemini配置方案
"""

import os
import asyncio
from langchain.chat_models import init_chat_model

# 设置环境变量
os.environ["TAVILY_API_KEY"] = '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'  # 设置Tavily搜索API密钥

# 禁用langsmith等付费服务
os.environ["LANGCHAIN_TRACING_V2"] = "false"  # 禁用LangSmith追踪
os.environ["LANGSMITH_API_KEY"] = ""  # 清空LangSmith API密钥

async def test_gemini_model_names():
    """测试不同的Gemini模型名称格式"""
    
    # 方案1：尝试使用转发节点（模拟OpenAI API）
    print("🔧 方案1：尝试通过转发节点使用Gemini")
    os.environ["GOOGLE_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE'  # 使用相同的API密钥
    
    model_names_to_test = [
        "gemini-2.5-flash",  # 直接模型名
        "google:gemini-2.5-flash",  # 带提供商前缀
        "gemini-1.5-flash",  # 已知存在的模型
        "google:gemini-1.5-flash",  # 带提供商前缀的已知模型
    ]
    
    for model_name in model_names_to_test:
        try:
            print(f"🧪 测试模型: {model_name}")
            
            model = init_chat_model(
                model=model_name,  # 测试模型名称
                api_key=os.environ["GOOGLE_API_KEY"],  # 使用API密钥
                max_tokens=100  # 限制token数量
            )
            
            response = await model.ainvoke("Hello, this is a test message.")  # 发送测试消息
            print(f"✅ {model_name} 连接成功!")
            print(f"📝 响应: {response.content[:100]}...")  # 打印响应内容前100字符
            return model_name  # 返回成功的模型名称
            
        except Exception as e:
            print(f"❌ {model_name} 失败: {str(e)[:100]}...")  # 打印错误信息前100字符
            continue
    
    return None  # 所有模型都失败

async def test_with_working_model(working_model_name):
    """使用工作的模型进行完整测试"""
    if not working_model_name:
        print("⚠️  没有找到工作的Gemini模型配置")
        return False
    
    print(f"\n🚀 使用 {working_model_name} 进行完整测试...")
    
    try:
        from open_deep_research.deep_researcher import deep_researcher_builder
        from langgraph.checkpoint.memory import MemorySaver
        import uuid
        
        # 构建研究图
        graph = deep_researcher_builder.compile(checkpointer=MemorySaver())  # 编译研究图
        
        # 配置参数 - 使用工作的模型，设置最大token
        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4()),  # 生成唯一线程ID
                "max_structured_output_retries": 3,  # 增加重试次数
                "allow_clarification": False,  # 禁用澄清问题以简化测试
                "max_concurrent_research_units": 3,  # 适中的并发数
                "search_api": "tavily",  # 使用Tavily搜索
                "max_researcher_iterations": 3,  # 增加迭代次数以获得更详细内容
                "max_react_tool_calls": 5,  # 增加工具调用次数
                # 所有模型都使用工作的Gemini模型，设置最大token
                "summarization_model": working_model_name,  # 摘要模型
                "summarization_model_max_tokens": 8192,  # 摘要模型最大token数
                "research_model": working_model_name,  # 研究模型
                "research_model_max_tokens": 8192,  # 研究模型最大token数
                "compression_model": working_model_name,  # 压缩模型
                "compression_model_max_tokens": 8192,  # 压缩模型最大token数
                "final_report_model": working_model_name,  # 最终报告模型
                "final_report_model_max_tokens": 8192,  # 最终报告模型最大token数
            }
        }
        
        # 执行研究任务 - 选择一个能产生长文本的主题
        test_query = "人工智能在医疗健康领域的最新突破与应用前景，包括医学影像诊断、药物研发、个性化治疗、远程医疗等方面的深度分析"  # 复杂查询以获得更长输出
        
        final_state = await graph.ainvoke(
            {"messages": [{"role": "user", "content": test_query}]},  # 输入消息
            config
        )
        
        print("✅ Gemini深度研究任务完成!")
        print(f"📊 最终状态键: {list(final_state.keys())}")  # 打印最终状态的键
        
        # 检查是否有最终消息
        if "messages" in final_state and final_state["messages"]:
            last_message = final_state["messages"][-1]  # 获取最后一条消息
            if hasattr(last_message, 'content'):
                content = last_message.content  # 获取完整消息内容
                print(f"💬 最终回复长度: {len(content)} 字符")
                print(f"💬 最终回复预览: {content[:500]}...")
                
                # 保存结果到examples文件夹
                output_file = "examples/gemini_max_output.md"  # 输出文件路径
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(f"# Gemini 2.5 Flash 最大输出测试结果\n\n")  # 写入标题
                    f.write(f"**测试查询**: {test_query}\n\n")  # 写入测试查询
                    f.write(f"**使用模型**: {working_model_name}\n\n")  # 写入使用的模型
                    f.write(f"**输出长度**: {len(content)} 字符\n\n")  # 写入输出长度
                    f.write(f"**配置说明**: 使用最大token设置(8192)进行深度研究\n\n")  # 写入配置说明
                    f.write(f"**研究结果**:\n\n{content}\n")  # 写入研究结果
                
                print(f"📁 结果已保存到: {output_file}")
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ 完整测试失败: {str(e)}")  # 打印错误信息
        return False

async def main():
    """主函数"""
    print("🧪 开始Gemini模型简单测试")
    print("=" * 60)
    
    # 测试不同的模型名称格式
    working_model = await test_gemini_model_names()  # 测试模型名称
    
    if working_model:
        print(f"\n🎉 找到工作的模型: {working_model}")
        
        # 使用工作的模型进行完整测试
        success = await test_with_working_model(working_model)  # 进行完整测试
        
        if success:
            print("\n" + "=" * 60)
            print("🎉 Gemini模型兼容性测试完全成功！")
            print(f"✅ 成功使用 {working_model} 生成最大长度研究报告")
            print("📝 结论：可以使用Gemini模型替代OpenAI模型")
        else:
            print("\n" + "=" * 60)
            print("⚠️  基础连接成功，但完整研究流程失败")
    else:
        print("\n" + "=" * 60)
        print("❌ 所有Gemini模型配置都失败了")
        print("💡 可能的原因：")
        print("   1. 转发节点不支持Google Gemini API")
        print("   2. 需要真实的Google API密钥")
        print("   3. 模型名称格式不正确")
        print("   4. 网络连接问题")

if __name__ == "__main__":
    asyncio.run(main())  # 运行主函数
