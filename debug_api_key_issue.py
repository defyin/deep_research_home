#!/usr/bin/env python3
"""
API Key问题调试
功能：调试API Key传递失败的具体原因
创建时间：2025-01-17
依赖说明：参考官方代码，找出API Key传递失败的根本原因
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

async def debug_api_key_issue():
    """调试API Key传递问题"""
    try:
        from open_deep_research.utils import get_api_key_for_model
        from open_deep_research.configuration import Configuration
        from langchain.chat_models import init_chat_model
        from langchain_core.runnables import RunnableConfig
        from langchain_core.messages import HumanMessage
        
        print("🔬 API Key传递问题调试")
        print("=" * 60)
        
        # 测试1: 检查环境变量
        print("🧪 测试1: 检查环境变量")
        api_key = os.getenv("OPENAI_API_KEY")
        print(f"   OPENAI_API_KEY: {api_key[:10]}..." if api_key else "   OPENAI_API_KEY: None")
        print(f"   GET_API_KEYS_FROM_CONFIG: {os.getenv('GET_API_KEYS_FROM_CONFIG')}")
        
        # 测试2: 创建配置
        print("\n🧪 测试2: 创建配置")
        config = {
            "configurable": {
                "summarization_model": "openai:gemini-2.5-flash",
                "summarization_model_max_tokens": 8192,
            }
        }
        runnable_config = RunnableConfig(configurable=config["configurable"])
        print(f"   config类型: {type(config)}")
        print(f"   runnable_config类型: {type(runnable_config)}")
        
        # 测试3: 测试get_api_key_for_model函数
        print("\n🧪 测试3: 测试get_api_key_for_model函数")
        
        # 使用dict config
        api_key_dict = get_api_key_for_model("openai:gemini-2.5-flash", config)
        print(f"   使用dict config: {api_key_dict[:10]}..." if api_key_dict else "   使用dict config: None")
        
        # 使用RunnableConfig
        api_key_runnable = get_api_key_for_model("openai:gemini-2.5-flash", runnable_config)
        print(f"   使用RunnableConfig: {api_key_runnable[:10]}..." if api_key_runnable else "   使用RunnableConfig: None")
        
        # 测试4: 测试模型初始化
        print("\n🧪 测试4: 测试模型初始化")
        
        try:
            # 使用正确的API Key初始化模型
            model = init_chat_model(
                model="openai:gemini-2.5-flash",
                max_tokens=8192,
                api_key=api_key,  # 直接使用环境变量中的API Key
                tags=["langsmith:nostream"]
            )
            print(f"   模型初始化成功: {type(model)}")
            
            # 测试模型调用
            print("\n🧪 测试5: 测试模型调用")
            response = await model.ainvoke([HumanMessage(content="Hello, this is a test.")])
            print(f"   模型调用成功: {response.content[:50]}...")
            
        except Exception as e:
            print(f"   ❌ 模型初始化或调用失败: {e}")
            
        # 测试6: 模拟真实的调用场景
        print("\n🧪 测试6: 模拟真实的调用场景")
        
        try:
            # 模拟tavily_search中的模型初始化
            configurable = Configuration.from_runnable_config(runnable_config)
            model_api_key = get_api_key_for_model(configurable.summarization_model, runnable_config)
            print(f"   获取的API Key: {model_api_key[:10]}..." if model_api_key else "   获取的API Key: None")
            
            if model_api_key:
                summarization_model = init_chat_model(
                    model=configurable.summarization_model,
                    max_tokens=configurable.summarization_model_max_tokens,
                    api_key=model_api_key,
                    tags=["langsmith:nostream"]
                )
                print(f"   模型初始化成功: {type(summarization_model)}")
                
                # 测试调用
                test_response = await summarization_model.ainvoke([HumanMessage(content="Test message")])
                print(f"   模型调用成功: {test_response.content[:50]}...")
            else:
                print("   ❌ 无法获取API Key")
                
        except Exception as e:
            print(f"   ❌ 真实场景测试失败: {e}")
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
    print("🔬 API Key传递问题调试")
    print("目标：找出API Key传递失败的根本原因")
    print("=" * 60)
    
    success = await debug_api_key_issue()
    
    print(f"\n{'='*60}")
    print("📋 调试总结:")
    
    if success:
        print("🎉 调试完成！")
        print("检查上述输出以确定问题所在")
    else:
        print("❌ 调试失败")
        print("需要进一步分析")

if __name__ == "__main__":
    asyncio.run(main())
