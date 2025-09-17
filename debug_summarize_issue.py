#!/usr/bin/env python3
"""
摘要功能问题调试
功能：专门调试summarize_webpage函数的API Key传递问题
创建时间：2025-01-17
依赖说明：找出summarize_webpage函数中API Key丢失的具体原因
"""

import os
import sys
import asyncio

# 添加项目路径
sys.path.insert(0, "src")

# 设置环境变量
os.environ["OPENAI_API_BASE"] = 'https://xiaoai.plus/v1'
os.environ["OPENAI_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE'
os.environ["TAVILY_API_KEY"] = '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'
os.environ["GET_API_KEYS_FROM_CONFIG"] = "false"

async def debug_summarize_issue():
    """调试summarize_webpage函数的问题"""
    try:
        from open_deep_research.utils import get_api_key_for_model, summarize_webpage
        from open_deep_research.configuration import Configuration
        from open_deep_research.state import Summary
        from langchain.chat_models import init_chat_model
        from langchain_core.runnables import RunnableConfig
        from langchain_core.messages import HumanMessage
        
        print("🔬 摘要功能问题调试")
        print("=" * 60)
        
        # 创建配置
        config = {
            "configurable": {
                "summarization_model": "openai:gemini-2.5-flash",
                "summarization_model_max_tokens": 8192,
                "max_structured_output_retries": 2,
            }
        }
        runnable_config = RunnableConfig(configurable=config["configurable"])
        configurable = Configuration.from_runnable_config(runnable_config)
        
        print("📊 配置信息:")
        print(f"   模型: {configurable.summarization_model}")
        print(f"   最大tokens: {configurable.summarization_model_max_tokens}")
        print(f"   重试次数: {configurable.max_structured_output_retries}")
        
        # 测试1: 检查API Key获取
        print("\n🧪 测试1: 检查API Key获取")
        model_api_key = get_api_key_for_model(configurable.summarization_model, runnable_config)
        print(f"   获取的API Key: {model_api_key[:10]}..." if model_api_key else "   获取的API Key: None")
        
        if not model_api_key:
            print("   ❌ API Key获取失败！")
            return False
        
        # 测试2: 模型初始化（完全按照tavily_search中的方式）
        print("\n🧪 测试2: 模型初始化")
        try:
            summarization_model = init_chat_model(
                model=configurable.summarization_model,
                max_tokens=configurable.summarization_model_max_tokens,
                api_key=model_api_key,
                tags=["langsmith:nostream"]
            ).with_structured_output(Summary).with_retry(stop_after_attempt=configurable.max_structured_output_retries)
            
            print(f"   ✅ 模型初始化成功: {type(summarization_model)}")
            
        except Exception as e:
            print(f"   ❌ 模型初始化失败: {e}")
            return False
        
        # 测试3: 直接测试模型调用
        print("\n🧪 测试3: 直接测试模型调用")
        try:
            from open_deep_research.prompts import summarize_webpage_prompt
            from open_deep_research.utils import get_today_str
            
            test_content = """
            这是一个关于AI医疗诊断的测试网页内容。
            人工智能在医疗诊断领域的应用正在快速发展。
            机器学习算法可以帮助医生更准确地诊断疾病。
            深度学习技术在医学影像分析中表现出色。
            """
            
            prompt_content = summarize_webpage_prompt.format(
                webpage_content=test_content, 
                date=get_today_str()
            )
            
            print(f"   Prompt长度: {len(prompt_content)} 字符")
            
            # 直接调用模型
            response = await summarization_model.ainvoke([HumanMessage(content=prompt_content)])
            print(f"   ✅ 模型调用成功!")
            print(f"   摘要: {response.summary[:100]}...")
            print(f"   关键摘录: {response.key_excerpts[:100]}...")
            
        except Exception as e:
            print(f"   ❌ 模型调用失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # 测试4: 测试summarize_webpage函数
        print("\n🧪 测试4: 测试summarize_webpage函数")
        try:
            result = await summarize_webpage(summarization_model, test_content)
            print(f"   ✅ summarize_webpage成功!")
            print(f"   结果长度: {len(result)} 字符")
            print(f"   结果预览: {result[:200]}...")
            
        except Exception as e:
            print(f"   ❌ summarize_webpage失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # 测试5: 模拟完整的tavily_search调用
        print("\n🧪 测试5: 模拟完整的tavily_search调用")
        try:
            from open_deep_research.utils import tavily_search_async
            
            # 执行搜索
            search_results = await tavily_search_async(
                ["AI医疗诊断"],
                max_results=2,
                topic="general",
                include_raw_content=True,
                config=runnable_config
            )
            
            print(f"   搜索结果数量: {len(search_results)}")
            
            # 处理结果
            unique_results = {}
            for response in search_results:
                for result in response['results']:
                    url = result['url']
                    if url not in unique_results:
                        unique_results[url] = {**result, "query": response['query']}
            
            print(f"   去重后结果数量: {len(unique_results)}")
            
            # 测试摘要任务
            max_char_to_include = 50_000
            summarization_tasks = [
                summarize_webpage(
                    summarization_model, 
                    result['raw_content'][:max_char_to_include]
                ) if result.get("raw_content") else None
                for result in unique_results.values()
            ]
            
            # 过滤掉None任务
            valid_tasks = [task for task in summarization_tasks if task is not None]
            print(f"   有效摘要任务数量: {len(valid_tasks)}")
            
            if valid_tasks:
                summaries = await asyncio.gather(*valid_tasks)
                print(f"   ✅ 摘要任务完成!")
                print(f"   摘要数量: {len(summaries)}")
                for i, summary in enumerate(summaries[:2]):  # 只显示前2个
                    print(f"   摘要{i+1}长度: {len(summary)} 字符")
            else:
                print("   ⚠️ 没有有效的摘要任务")
            
        except Exception as e:
            print(f"   ❌ 完整调用测试失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("🔬 摘要功能问题调试")
    print("目标：找出summarize_webpage函数API Key传递失败的原因")
    print("=" * 60)
    
    success = await debug_summarize_issue()
    
    print(f"\n{'='*60}")
    print("📋 调试总结:")
    
    if success:
        print("🎉 摘要功能调试成功！")
        print("✅ API Key传递正常")
        print("✅ 模型初始化正常")
        print("✅ 摘要功能正常")
        print("\n🤔 如果test_gemini_compatibility.py仍然失败，")
        print("   问题可能在于深度研究框架的其他部分")
    else:
        print("❌ 摘要功能调试失败")
        print("需要进一步分析问题")

if __name__ == "__main__":
    asyncio.run(main())
