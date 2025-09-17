#!/usr/bin/env python3
"""
可配置模型调试
功能：调试configurable_model的API Key传递问题
创建时间：2025-01-17
依赖说明：找出configurable_model.with_config()中API Key传递失败的原因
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

async def debug_configurable_model():
    """调试configurable_model的问题"""
    try:
        from open_deep_research.utils import get_api_key_for_model
        from open_deep_research.configuration import Configuration
        from open_deep_research.state import ResearchQuestion
        from langchain.chat_models import init_chat_model
        from langchain_core.runnables import RunnableConfig
        from langchain_core.messages import HumanMessage
        
        print("🔬 可配置模型调试")
        print("=" * 60)
        
        # 创建配置
        config = {
            "configurable": {
                "research_model": "openai:gemini-2.5-flash",
                "research_model_max_tokens": 4096,
                "max_structured_output_retries": 2,
            }
        }
        runnable_config = RunnableConfig(configurable=config["configurable"])
        configurable = Configuration.from_runnable_config(runnable_config)
        
        print("📊 配置信息:")
        print(f"   研究模型: {configurable.research_model}")
        print(f"   最大tokens: {configurable.research_model_max_tokens}")
        print(f"   重试次数: {configurable.max_structured_output_retries}")
        
        # 测试1: 检查API Key获取
        print("\n🧪 测试1: 检查API Key获取")
        api_key = get_api_key_for_model(configurable.research_model, runnable_config)
        print(f"   获取的API Key: {api_key[:10]}..." if api_key else "   获取的API Key: None")
        
        if not api_key:
            print("   ❌ API Key获取失败！")
            return False
        
        # 测试2: 创建configurable_model（模拟deep_researcher.py中的方式）
        print("\n🧪 测试2: 创建configurable_model")
        try:
            configurable_model = init_chat_model(
                configurable_fields=("model", "max_tokens", "api_key"),
            )
            print(f"   ✅ configurable_model创建成功: {type(configurable_model)}")
            
        except Exception as e:
            print(f"   ❌ configurable_model创建失败: {e}")
            return False
        
        # 测试3: 创建research_model_config（模拟write_research_brief中的方式）
        print("\n🧪 测试3: 创建research_model_config")
        research_model_config = {
            "model": configurable.research_model,
            "max_tokens": configurable.research_model_max_tokens,
            "api_key": api_key,
            "tags": ["langsmith:nostream"]
        }
        print(f"   research_model_config: {research_model_config}")
        
        # 测试4: 使用with_config配置模型
        print("\n🧪 测试4: 使用with_config配置模型")
        try:
            research_model = configurable_model.with_structured_output(ResearchQuestion).with_retry(stop_after_attempt=configurable.max_structured_output_retries).with_config(research_model_config)
            print(f"   ✅ research_model配置成功: {type(research_model)}")
            
        except Exception as e:
            print(f"   ❌ research_model配置失败: {e}")
            return False
        
        # 测试5: 测试模型调用
        print("\n🧪 测试5: 测试模型调用")
        try:
            from open_deep_research.prompts import transform_messages_into_research_topic_prompt
            from open_deep_research.utils import get_today_str
            from langchain_core.messages import get_buffer_string
            
            test_messages = [HumanMessage(content="AI在医疗诊断中的最新应用")]
            prompt_content = transform_messages_into_research_topic_prompt.format(
                messages=get_buffer_string(test_messages),
                date=get_today_str()
            )
            
            print(f"   Prompt长度: {len(prompt_content)} 字符")
            
            # 调用模型
            response = await research_model.ainvoke([HumanMessage(content=prompt_content)])
            print(f"   ✅ 模型调用成功!")
            print(f"   研究简报: {response.research_brief[:100]}...")
            
        except Exception as e:
            print(f"   ❌ 模型调用失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        # 测试6: 对比直接初始化的方式
        print("\n🧪 测试6: 对比直接初始化的方式")
        try:
            direct_model = init_chat_model(
                model=configurable.research_model,
                max_tokens=configurable.research_model_max_tokens,
                api_key=api_key,
                tags=["langsmith:nostream"]
            ).with_structured_output(ResearchQuestion).with_retry(stop_after_attempt=configurable.max_structured_output_retries)
            
            print(f"   ✅ 直接模型创建成功: {type(direct_model)}")
            
            # 测试直接模型调用
            direct_response = await direct_model.ainvoke([HumanMessage(content=prompt_content)])
            print(f"   ✅ 直接模型调用成功!")
            print(f"   研究简报: {direct_response.research_brief[:100]}...")
            
        except Exception as e:
            print(f"   ❌ 直接模型调用失败: {e}")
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
    print("🔬 可配置模型调试")
    print("目标：找出configurable_model.with_config()中API Key传递失败的原因")
    print("=" * 60)
    
    success = await debug_configurable_model()
    
    print(f"\n{'='*60}")
    print("📋 调试总结:")
    
    if success:
        print("🎉 可配置模型调试成功！")
        print("✅ API Key传递正常")
        print("✅ 模型配置正常")
        print("✅ 模型调用正常")
        print("\n💡 如果测试成功但deep_researcher仍然失败，")
        print("   可能需要检查其他配置或环境问题")
    else:
        print("❌ 可配置模型调试失败")
        print("需要修复configurable_model的使用方式")

if __name__ == "__main__":
    asyncio.run(main())
