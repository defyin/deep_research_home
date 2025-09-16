#!/usr/bin/env python3
"""
Gemini转发节点最佳实践测试
功能：验证通过转发节点使用Gemini模型的最佳配置方法
创建时间：2025-01-15
依赖说明：测试不同的LangChain配置方式以实现Gemini兼容性
"""

import os
import sys
import json
from pathlib import Path

# 设置环境变量 - 使用转发节点
os.environ["OPENAI_API_BASE"] = 'https://xiaoai.plus/v1'
os.environ["OPENAI_API_KEY"] = 'sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE'
os.environ["TAVILY_API_KEY"] = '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'

def test_method_1_openai_provider():
    """方案A：强制使用OpenAI提供商"""
    print("🧪 测试方案A：强制使用OpenAI提供商")
    print("=" * 60)
    
    try:
        from langchain.chat_models import init_chat_model
        
        # 方法1：使用openai:模型名称格式
        model = init_chat_model(
            model="openai:gemini-2.5-flash",  # 强制OpenAI提供商
            api_key=os.environ["OPENAI_API_KEY"],
        )
        
        print(f"✅ 模型初始化成功: {model}")
        
        # 测试简单对话
        response = model.invoke("请用中文简单介绍一下你自己，并说明你是什么模型")
        print(f"📝 模型响应: {response.content}")
        
        return True, response.content
        
    except Exception as e:
        print(f"❌ 方案A失败: {e}")
        return False, str(e)

def test_method_2_explicit_provider():
    """方案B：显式指定提供商参数"""
    print("\n🧪 测试方案B：显式指定提供商参数")
    print("=" * 60)
    
    try:
        from langchain.chat_models import init_chat_model
        
        # 方法2：显式指定model_provider
        model = init_chat_model(
            model="gemini-2.5-flash",
            model_provider="openai",  # 显式指定提供商
            api_key=os.environ["OPENAI_API_KEY"],
        )
        
        print(f"✅ 模型初始化成功: {model}")
        
        # 测试简单对话
        response = model.invoke("请用中文写一首关于人工智能的短诗")
        print(f"📝 模型响应: {response.content}")
        
        return True, response.content
        
    except Exception as e:
        print(f"❌ 方案B失败: {e}")
        return False, str(e)

def test_method_3_direct_openai():
    """方案C：直接使用OpenAI客户端"""
    print("\n🧪 测试方案C：直接使用OpenAI客户端")
    print("=" * 60)
    
    try:
        from langchain_openai import ChatOpenAI
        
        # 方法3：直接使用ChatOpenAI
        model = ChatOpenAI(
            model="gemini-2.5-flash",
            api_key=os.environ["OPENAI_API_KEY"],
            base_url=os.environ["OPENAI_API_BASE"],
            max_tokens=1000,  # 测试最大输出
            temperature=0.7
        )
        
        print(f"✅ 模型初始化成功: {model}")
        
        # 测试长文本生成
        response = model.invoke("请用中文详细解释什么是大语言模型，包括其工作原理、应用场景和发展趋势")
        print(f"📝 模型响应: {response.content}")
        
        return True, response.content
        
    except Exception as e:
        print(f"❌ 方案C失败: {e}")
        return False, str(e)

def test_deep_research_integration():
    """方案D：集成到深度研究框架"""
    print("\n🧪 测试方案D：集成到深度研究框架")
    print("=" * 60)

    try:
        # 添加项目路径
        project_root = Path(__file__).parent
        src_path = project_root / "src"
        sys.path.insert(0, str(src_path))

        from open_deep_research.deep_researcher import deep_researcher
        from open_deep_research.configuration import Configuration

        # 创建配置 - 强制使用OpenAI提供商的Gemini模型
        config = Configuration(
            research_model="openai:gemini-2.5-flash",  # 关键配置
            compression_model="openai:gemini-2.5-flash",
            final_report_model="openai:gemini-2.5-flash",
            summarization_model="openai:gemini-2.5-flash",
            max_sections=2,  # 减少sections以快速测试
            max_search_results_per_section=2,
            tavily_api_key=os.environ["TAVILY_API_KEY"],
            allow_clarification=False  # 跳过用户确认
        )

        print(f"✅ 配置创建成功: {config.research_model}")
        print(f"✅ 深度研究工作流加载成功")

        # 执行简短研究
        topic = "人工智能在教育领域的最新应用"
        print(f"🔍 开始研究主题: {topic}")

        # 使用异步调用
        import asyncio

        async def run_research():
            result = await deep_researcher.ainvoke(
                {"messages": [{"role": "user", "content": topic}]},
                config={"configurable": config.model_dump()}
            )
            return result

        # 运行异步研究
        result = asyncio.run(run_research())

        # 提取最终报告
        final_report = result.get("final_report", "未生成报告")

        # 保存结果
        output_file = "examples/gemini_best_practice_output.md"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_report)

        print(f"✅ 研究完成，结果已保存到: {output_file}")
        print(f"📄 结果预览: {final_report[:200]}...")

        return True, f"研究完成，共{len(final_report)}字符"

    except Exception as e:
        print(f"❌ 方案D失败: {e}")
        import traceback
        traceback.print_exc()
        return False, str(e)

def main():
    """主测试函数"""
    print("🚀 Gemini转发节点最佳实践测试")
    print("=" * 80)
    print(f"🔧 API Base: {os.environ['OPENAI_API_BASE']}")
    print(f"🔑 API Key: {os.environ['OPENAI_API_KEY'][:20]}...")
    print("=" * 80)
    
    results = {}
    
    # 测试各种方案
    methods = [
        ("方案A-OpenAI提供商", test_method_1_openai_provider),
        ("方案B-显式提供商", test_method_2_explicit_provider), 
        ("方案C-直接OpenAI", test_method_3_direct_openai),
        ("方案D-深度研究集成", test_deep_research_integration)
    ]
    
    for method_name, test_func in methods:
        try:
            success, result = test_func()
            results[method_name] = {"success": success, "result": result}
        except Exception as e:
            results[method_name] = {"success": False, "result": str(e)}
    
    # 生成测试报告
    print("\n" + "=" * 80)
    print("📊 测试结果汇总")
    print("=" * 80)
    
    for method_name, result in results.items():
        status = "✅ 成功" if result["success"] else "❌ 失败"
        print(f"{method_name}: {status}")
        if not result["success"]:
            print(f"   错误: {result['result']}")
    
    # 保存详细报告
    report = {
        "test_time": "2025-01-15",
        "api_base": os.environ["OPENAI_API_BASE"],
        "results": results
    }
    
    with open("gemini_best_practice_report.json", 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n📁 详细报告已保存到: gemini_best_practice_report.json")
    
    # 推荐最佳方案
    successful_methods = [name for name, result in results.items() if result["success"]]
    if successful_methods:
        print(f"\n🏆 推荐使用: {successful_methods[0]}")
    else:
        print(f"\n⚠️  所有方案都失败了，需要进一步调试")

if __name__ == "__main__":
    main()
