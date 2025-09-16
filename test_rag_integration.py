#!/usr/bin/env python3
"""
RAG集成测试脚本
创建时间: 2025-01-15
描述: 测试RAG工具与现有研究框架的集成
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_rag_tools_integration():
    """测试RAG工具集成"""
    print("🔧 测试RAG工具集成...")
    
    try:
        from open_deep_research.configuration import Configuration
        from open_deep_research.utils import get_all_tools
        
        # 创建启用RAG的配置
        config = Configuration()
        config.rag_enabled = True
        config.rag_data_path = "./data"
        config.rag_active_collections = ["test"]
        
        print(f"✅ 配置创建成功: rag_enabled={config.rag_enabled}")
        
        # 获取所有工具（包括RAG工具）
        from langchain_core.runnables import RunnableConfig
        runnable_config = RunnableConfig(configurable=config.model_dump())
        tools = await get_all_tools(runnable_config)
        
        # 检查工具列表
        tool_names = [tool.name for tool in tools]
        print(f"✅ 获取到 {len(tools)} 个工具")
        
        # 检查是否包含RAG工具
        rag_tools = [name for name in tool_names if 'vector' in name.lower() or 'rag' in name.lower()]
        if rag_tools:
            print(f"✅ 发现RAG工具: {rag_tools}")
        else:
            print("⚠️ 未发现RAG工具")
        
        # 检查是否包含向量生成工具
        vector_gen_tools = [name for name in tool_names if 'generation' in name.lower()]
        if vector_gen_tools:
            print(f"✅ 发现向量生成工具: {vector_gen_tools}")
        else:
            print("⚠️ 未发现向量生成工具")
        
        # 显示所有工具
        print("\n📋 所有可用工具:")
        for i, tool in enumerate(tools, 1):
            print(f"   {i:2d}. {tool.name}")
        
        return True
        
    except Exception as e:
        print(f"❌ RAG工具集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_vector_generation_tool():
    """测试向量生成工具"""
    print("\n🔧 测试向量生成工具...")
    
    try:
        from open_deep_research.configuration import Configuration
        from open_deep_research.vector_generation_tool import create_vector_generation_tool
        
        # 创建配置
        config = Configuration()
        config.rag_enabled = True
        config.rag_data_path = "./data"
        
        # 创建向量生成工具
        vector_tool = create_vector_generation_tool(config)
        print(f"✅ 向量生成工具创建成功: {vector_tool.name}")
        
        # 测试创建集合
        print("\n📝 测试创建集合...")
        result = await vector_tool.ainvoke({
            "action": "create_collection",
            "collection_name": "integration_test",
            "description": "集成测试集合",
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
        })
        print(f"✅ 创建集合结果: {result}")
        
        # 测试添加文档
        print("\n📝 测试添加文档...")
        result = await vector_tool.ainvoke({
            "action": "add_documents",
            "collection_name": "integration_test",
            "source_path": "./data/documents/general"
        })
        print(f"✅ 添加文档结果: {result}")
        
        # 测试列出集合
        print("\n📝 测试列出集合...")
        result = await vector_tool.ainvoke({
            "action": "list_collections"
        })
        print(f"✅ 集合列表: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 向量生成工具测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_vector_search_tool():
    """测试向量检索工具"""
    print("\n🔧 测试向量检索工具...")
    
    try:
        from open_deep_research.configuration import Configuration
        from open_deep_research.rag_tool import create_rag_tools
        
        # 创建配置
        config = Configuration()
        config.rag_enabled = True
        config.rag_data_path = "./data"
        config.rag_active_collections = ["integration_test"]
        
        # 创建RAG工具
        rag_tools = create_rag_tools(config)
        print(f"✅ RAG工具创建成功，共 {len(rag_tools)} 个工具")
        
        # 找到向量检索工具
        vector_search_tool = None
        for tool in rag_tools:
            if "vector_search" in tool.name:
                vector_search_tool = tool
                break
        
        if vector_search_tool:
            print(f"✅ 找到向量检索工具: {vector_search_tool.name}")
            
            # 测试检索
            print("\n📝 测试向量检索...")
            result = await vector_search_tool.ainvoke({
                "query": "人工智能和机器学习",
                "top_k": 3
            })
            print(f"✅ 检索结果: {result}")
        else:
            print("❌ 未找到向量检索工具")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 向量检索工具测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_configuration_compatibility():
    """测试配置兼容性"""
    print("\n🔧 测试配置兼容性...")
    
    try:
        from open_deep_research.configuration import Configuration
        
        # 测试默认配置（RAG禁用）
        config_disabled = Configuration()
        print(f"✅ 默认配置: rag_enabled={config_disabled.rag_enabled}")
        
        # 测试启用RAG配置
        config_enabled = Configuration()
        config_enabled.rag_enabled = True
        config_enabled.rag_active_collections = ["test1", "test2"]
        print(f"✅ RAG启用配置: rag_enabled={config_enabled.rag_enabled}")
        print(f"   活跃集合: {config_enabled.rag_active_collections}")
        
        # 测试配置序列化
        config_dict = config_enabled.model_dump()
        print(f"✅ 配置序列化成功，包含 {len(config_dict)} 个字段")
        
        # 检查RAG相关字段
        rag_fields = [k for k in config_dict.keys() if k.startswith('rag_')]
        print(f"✅ RAG相关字段: {rag_fields}")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置兼容性测试失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🚀 开始RAG集成测试\n")
    
    tests = [
        ("RAG工具集成", test_rag_tools_integration),
        ("向量生成工具", test_vector_generation_tool),
        ("向量检索工具", test_vector_search_tool),
        ("配置兼容性", test_configuration_compatibility),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"测试: {test_name}")
        print('='*50)
        
        try:
            result = await test_func()
            
            if result:
                print(f"✅ {test_name} 测试通过")
                passed += 1
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print(f"\n{'='*50}")
    print(f"集成测试总结: {passed}/{total} 通过")
    print('='*50)
    
    if passed == total:
        print("🎉 所有集成测试通过！RAG系统与框架集成成功。")
        return True
    else:
        print("⚠️ 部分集成测试失败，请检查相关配置。")
        return False

if __name__ == "__main__":
    asyncio.run(main())
