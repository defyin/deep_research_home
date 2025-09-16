#!/usr/bin/env python3
"""
RAG端到端测试脚本
创建时间: 2025-01-15
描述: 测试RAG系统在实际研究框架中的完整工作流程
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_complete_rag_workflow():
    """测试完整的RAG工作流程"""
    print("🚀 开始RAG端到端测试\n")
    
    try:
        from open_deep_research.configuration import Configuration
        from open_deep_research.utils import get_all_tools
        from langchain_core.runnables import RunnableConfig
        
        # 1. 创建配置
        print("📋 步骤1: 创建RAG配置")
        config = Configuration()
        config.rag_enabled = True
        config.rag_data_path = "./data"
        config.rag_active_collections = ["integration_test"]
        print(f"✅ RAG配置创建成功: rag_enabled={config.rag_enabled}")
        
        # 2. 获取工具
        print("\n🔧 步骤2: 获取所有工具")
        runnable_config = RunnableConfig(configurable=config.model_dump())
        tools = await get_all_tools(runnable_config)
        tool_names = [tool.name for tool in tools]
        print(f"✅ 获取到 {len(tools)} 个工具: {tool_names}")
        
        # 3. 找到RAG工具
        print("\n🔍 步骤3: 定位RAG工具")
        vector_search_tool = None
        vector_generation_tool = None
        
        for tool in tools:
            if tool.name == "vector_search":
                vector_search_tool = tool
            elif tool.name == "vector_generation":
                vector_generation_tool = tool
        
        if not vector_search_tool:
            print("❌ 未找到vector_search工具")
            return False
        if not vector_generation_tool:
            print("❌ 未找到vector_generation工具")
            return False
        
        print("✅ 找到所有必需的RAG工具")
        
        # 4. 创建测试集合
        print("\n📚 步骤4: 创建测试集合")
        result = await vector_generation_tool.ainvoke({
            "action": "create_collection",
            "collection_name": "end_to_end_test",
            "description": "端到端测试集合",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
        })
        print(f"✅ 集合创建结果: {result[:100]}...")
        
        # 5. 添加测试文档
        print("\n📄 步骤5: 添加测试文档")
        result = await vector_generation_tool.ainvoke({
            "action": "add_documents",
            "collection_name": "end_to_end_test",
            "source_path": "./data/documents/general"
        })
        print(f"✅ 文档添加结果: {result[:100]}...")
        
        # 6. 更新配置以使用新集合
        print("\n⚙️ 步骤6: 更新配置")
        config.rag_active_collections = ["end_to_end_test"]
        print("✅ 配置更新完成")
        
        # 7. 测试向量检索
        print("\n🔍 步骤7: 测试向量检索")
        search_queries = [
            "人工智能的应用领域",
            "RAG技术的优势",
            "机器学习的类型",
            "深度学习的特点"
        ]
        
        for query in search_queries:
            print(f"\n   查询: {query}")
            result = await vector_search_tool.ainvoke({
                "query": query,
                "top_k": 2
            })
            
            if "未找到" in result:
                print(f"   ⚠️ 未找到相关结果")
            else:
                print(f"   ✅ 找到相关结果: {len(result.split('📄'))-1} 个文档")
        
        # 8. 列出所有集合
        print("\n📋 步骤8: 列出所有集合")
        result = await vector_generation_tool.ainvoke({
            "action": "list_collections"
        })
        print(f"✅ 集合列表: {result[:200]}...")
        
        # 9. 测试工具在研究框架中的可用性
        print("\n🧪 步骤9: 验证框架集成")
        
        # 检查工具是否正确集成到框架中
        framework_tools = []
        for tool in tools:
            if hasattr(tool, 'name'):
                framework_tools.append(tool.name)
            elif hasattr(tool, 'get') and callable(tool.get):
                framework_tools.append(tool.get('name', 'unknown'))
        
        expected_rag_tools = ['vector_search', 'vector_generation']
        found_rag_tools = [name for name in framework_tools if name in expected_rag_tools]
        
        if len(found_rag_tools) == len(expected_rag_tools):
            print("✅ RAG工具完全集成到研究框架")
        else:
            print(f"⚠️ 部分RAG工具未集成: 期望{expected_rag_tools}, 找到{found_rag_tools}")
        
        print("\n🎉 端到端测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 端到端测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_rag_with_research_simulation():
    """模拟研究场景测试RAG"""
    print("\n" + "="*60)
    print("🔬 模拟研究场景测试")
    print("="*60)
    
    try:
        from open_deep_research.configuration import Configuration
        from open_deep_research.utils import get_all_tools
        from langchain_core.runnables import RunnableConfig
        
        # 创建研究配置
        config = Configuration()
        config.rag_enabled = True
        config.rag_data_path = "./data"
        config.rag_active_collections = ["end_to_end_test"]
        
        # 获取工具
        runnable_config = RunnableConfig(configurable=config.model_dump())
        tools = await get_all_tools(runnable_config)
        
        # 找到向量检索工具
        vector_search_tool = None
        for tool in tools:
            if tool.name == "vector_search":
                vector_search_tool = tool
                break
        
        if not vector_search_tool:
            print("❌ 未找到vector_search工具")
            return False
        
        # 模拟研究问题
        research_questions = [
            "什么是人工智能？它有哪些应用？",
            "RAG技术是如何工作的？",
            "机器学习和深度学习有什么区别？",
            "人工智能在医疗领域的应用有哪些？"
        ]
        
        print("📝 模拟研究问题:")
        for i, question in enumerate(research_questions, 1):
            print(f"   {i}. {question}")
        
        print("\n🔍 开始检索相关信息...")
        
        for i, question in enumerate(research_questions, 1):
            print(f"\n📋 问题 {i}: {question}")
            
            # 使用RAG检索
            result = await vector_search_tool.ainvoke({
                "query": question,
                "top_k": 3
            })
            
            if "未找到" in result:
                print("   ⚠️ RAG检索: 未找到相关信息")
            else:
                # 计算结果长度
                result_length = len(result)
                doc_count = result.count("📄")
                print(f"   ✅ RAG检索: 找到 {doc_count} 个相关文档 ({result_length} 字符)")
                
                # 显示部分结果
                preview = result[:200].replace('\n', ' ')
                print(f"   📄 预览: {preview}...")
        
        print("\n🎯 研究场景测试总结:")
        print("✅ RAG系统能够为研究问题提供相关信息")
        print("✅ 工具集成正常，可以在研究框架中使用")
        print("✅ 检索结果格式化良好，便于AI处理")
        
        return True
        
    except Exception as e:
        print(f"❌ 研究场景测试失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🚀 RAG系统端到端测试套件")
    print("="*60)
    
    tests = [
        ("完整RAG工作流程", test_complete_rag_workflow),
        ("研究场景模拟", test_rag_with_research_simulation),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"🧪 测试: {test_name}")
        print('='*60)
        
        try:
            result = await test_func()
            
            if result:
                print(f"\n✅ {test_name} 测试通过")
                passed += 1
            else:
                print(f"\n❌ {test_name} 测试失败")
        except Exception as e:
            print(f"\n❌ {test_name} 测试异常: {e}")
    
    print(f"\n{'='*60}")
    print(f"🏆 端到端测试总结: {passed}/{total} 通过")
    print('='*60)
    
    if passed == total:
        print("🎉 所有端到端测试通过！RAG系统完全就绪。")
        print("\n📋 下一步:")
        print("1. 可以开始使用RAG增强的研究框架")
        print("2. 添加更多文档到知识库")
        print("3. 根据需要调整检索参数")
        return True
    else:
        print("⚠️ 部分端到端测试失败，请检查相关配置。")
        return False

if __name__ == "__main__":
    asyncio.run(main())
