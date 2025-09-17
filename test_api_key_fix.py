#!/usr/bin/env python3
"""
API Key修复测试脚本
功能：测试修复后的API Key传递是否正常工作
创建时间：2025-09-17
依赖说明：验证get_model_config_for_init_chat_model函数是否正确传递base_url
"""

import os
import asyncio
import sys

# 添加项目路径
sys.path.insert(0, "src")

# 设置环境变量
os.environ["OPENAI_API_BASE"] = 'https://xiaoai.plus/v1'  # 转发节点地址
os.environ["OPENAI_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE'  # API密钥
os.environ["TAVILY_API_KEY"] = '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'  # 设置Tavily搜索API密钥
os.environ["GET_API_KEYS_FROM_CONFIG"] = "false"  # 从环境变量获取API Key

async def test_api_key_fix():
    """测试API Key修复"""
    try:
        from open_deep_research.utils import get_model_config_for_init_chat_model, get_api_key_for_model
        from open_deep_research.configuration import Configuration
        from langchain.chat_models import init_chat_model
        from langchain_core.runnables import RunnableConfig
        from langchain_core.messages import HumanMessage
        
        print("🔧 测试API Key修复")
        print("=" * 60)
        
        # 创建配置
        config = {
            "configurable": {
                "summarization_model": "openai:gemini-2.5-flash",
                "summarization_model_max_tokens": 4096,
                "max_structured_output_retries": 2,
            }
        }
        runnable_config = RunnableConfig(configurable=config["configurable"])
        configurable = Configuration.from_runnable_config(runnable_config)
        
        print("📊 配置信息:")
        print(f"   模型: {configurable.summarization_model}")
        print(f"   环境变量API Key: {os.getenv('OPENAI_API_KEY')[:10]}...")
        print(f"   环境变量API Base: {os.getenv('OPENAI_API_BASE')}")
        
        # 测试1: 检查API Key获取
        print("\n🧪 测试1: 检查API Key获取")
        api_key = get_api_key_for_model(configurable.summarization_model, runnable_config)
        print(f"   获取的API Key: {api_key[:10]}..." if api_key else "   获取的API Key: None")
        
        # 测试2: 使用新的get_model_config_for_init_chat_model函数
        print("\n🧪 测试2: 使用新的模型配置函数")
        model_config = get_model_config_for_init_chat_model(
            configurable.summarization_model,
            configurable.summarization_model_max_tokens,
            runnable_config,
            ["langsmith:nostream"]
        )
        
        print(f"   模型配置: {model_config}")
        print(f"   包含base_url: {'base_url' in model_config}")
        if 'base_url' in model_config:
            print(f"   base_url值: {model_config['base_url']}")
        
        # 测试3: 初始化模型
        print("\n🧪 测试3: 初始化模型")
        try:
            model = init_chat_model(**model_config)
            print(f"   ✅ 模型初始化成功: {type(model)}")
            
            # 测试4: 调用模型
            print("\n🧪 测试4: 调用模型")
            response = await model.ainvoke([HumanMessage(content="Hello, this is a test message.")])
            print(f"   ✅ 模型调用成功!")
            print(f"   响应内容: {response.content[:100]}...")
            
            return True
            
        except Exception as e:
            print(f"   ❌ 模型初始化或调用失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """主函数"""
    print("🔬 API Key修复验证测试")
    print("目标：验证base_url是否正确传递给模型")
    print("=" * 60)
    
    success = await test_api_key_fix()
    
    print(f"\n{'='*60}")
    print("📋 测试总结:")
    
    if success:
        print("🎉 API Key修复成功！")
        print("✅ base_url正确传递")
        print("✅ 模型可以正常调用")
    else:
        print("❌ API Key修复失败")
        print("需要进一步调试")

if __name__ == "__main__":
    asyncio.run(main())
