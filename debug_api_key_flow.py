#!/usr/bin/env python3
"""
调试API Key传递流程
功能：追踪API Key在整个调用链中的传递过程
创建时间：2025-01-17
依赖说明：调试深度研究框架中的API Key传递问题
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

async def debug_api_key_flow():
    """调试API Key传递流程"""
    try:
        from open_deep_research.utils import get_api_key_for_model, summarize_webpage
        from open_deep_research.configuration import Configuration
        from langchain_core.runnables import RunnableConfig
        
        print("🔍 调试API Key传递流程")
        print("=" * 60)
        
        # 创建配置
        config = Configuration()
        config.summarization_model = "openai:gemini-2.5-flash"
        config.summarization_model_max_tokens = 8192
        config.max_structured_output_retries = 3
        
        runnable_config = RunnableConfig(configurable=config.model_dump())

        # 也测试dict格式的config（这可能是问题所在）
        dict_config = {"configurable": config.model_dump()}
        
        print("📊 配置信息:")
        print(f"   summarization_model: {config.summarization_model}")
        print(f"   环境变量API Key: {os.getenv('OPENAI_API_KEY')[:10]}...")
        print(f"   GET_API_KEYS_FROM_CONFIG: {os.getenv('GET_API_KEYS_FROM_CONFIG')}")
        
        # 测试1: 直接调用get_api_key_for_model
        print("\n🧪 测试1: 直接调用get_api_key_for_model")
        try:
            api_key = get_api_key_for_model(config.summarization_model, runnable_config)
            print(f"   ✅ 获取API Key成功: {api_key[:10] + '...' if api_key else 'None'}")
        except Exception as e:
            print(f"   ❌ 获取API Key失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 测试2: 测试summarize_webpage函数
        print("\n🧪 测试2: 测试summarize_webpage函数")
        try:
            test_content = "This is a test webpage content about AI in healthcare."
            test_url = "https://example.com/test"
            
            # 添加调试信息到summarize_webpage调用
            print(f"   调用参数:")
            print(f"     content: {test_content[:50]}...")
            print(f"     url: {test_url}")
            print(f"     config: {type(runnable_config)}")
            print(f"     config.configurable: {runnable_config.configurable}")
            
            result = await summarize_webpage(test_content, test_url, runnable_config)
            print(f"   ✅ summarize_webpage成功: {result[:100]}...")
            
        except Exception as e:
            print(f"   ❌ summarize_webpage失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 测试3: 检查config传递
        print("\n🧪 测试3: 检查config传递")
        try:
            print(f"   runnable_config类型: {type(runnable_config)}")
            print(f"   runnable_config.configurable: {runnable_config.configurable}")
            
            # 检查Configuration.from_runnable_config
            from open_deep_research.configuration import Configuration
            config_from_runnable = Configuration.from_runnable_config(runnable_config)
            print(f"   从runnable_config恢复的配置:")
            print(f"     summarization_model: {config_from_runnable.summarization_model}")
            print(f"     summarization_model_max_tokens: {config_from_runnable.summarization_model_max_tokens}")
            
        except Exception as e:
            print(f"   ❌ config传递检查失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 测试4: 模拟真实的调用链
        print("\n🧪 测试4: 模拟真实的调用链")
        try:
            from langchain.chat_models import init_chat_model
            from open_deep_research.state import Summary
            from open_deep_research.prompts import summarize_webpage_prompt
            from open_deep_research.utils import get_today_str
            from langchain_core.messages import HumanMessage
            
            # 获取API Key
            api_key = get_api_key_for_model(config.summarization_model, runnable_config)
            print(f"   步骤1 - 获取API Key: {api_key[:10] + '...' if api_key else 'None'}")
            
            # 初始化模型
            summarization_model = init_chat_model(
                model=config.summarization_model,
                max_tokens=config.summarization_model_max_tokens,
                api_key=api_key,
                tags=["langsmith:nostream"]
            ).with_structured_output(Summary).with_retry(stop_after_attempt=config.max_structured_output_retries)
            
            print(f"   步骤2 - 模型初始化: {type(summarization_model)}")
            
            # 创建prompt
            test_content = "This is a test webpage content about AI in healthcare applications."
            prompt = summarize_webpage_prompt.format(webpage_content=test_content, date=get_today_str())
            print(f"   步骤3 - 创建prompt: {len(prompt)} 字符")
            
            # 调用模型
            response = await summarization_model.ainvoke([HumanMessage(content=prompt)])
            print(f"   步骤4 - 模型调用成功: {response.summary[:50]}...")
            
        except Exception as e:
            print(f"   ❌ 真实调用链失败: {e}")
            import traceback
            traceback.print_exc()
        
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("🔬 API Key传递流程调试")
    print("目标：找出API Key在哪个环节丢失")
    print("=" * 60)
    
    success = await debug_api_key_flow()
    
    print(f"\n{'='*60}")
    print("📋 调试总结:")
    
    if success:
        print("🎉 调试完成！")
        print("检查上述输出以确定问题所在")
    else:
        print("❌ 调试失败")

if __name__ == "__main__":
    asyncio.run(main())
