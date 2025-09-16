#!/usr/bin/env python3
"""
RAG基础功能测试脚本
创建时间: 2025-01-15
描述: 测试RAG系统的基本功能，包括配置、文档加载、向量生成和检索
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """测试模块导入"""
    print("🔧 测试模块导入...")
    
    try:
        from open_deep_research.configuration import Configuration, EmbeddingProvider
        print("✅ Configuration 导入成功")
    except ImportError as e:
        print(f"❌ Configuration 导入失败: {e}")
        return False
    
    try:
        # 检查是否有chromadb
        import chromadb
        print("✅ ChromaDB 导入成功")
    except ImportError as e:
        print(f"❌ ChromaDB 导入失败: {e}")
        print("   请运行: uv add chromadb sentence-transformers")
        return False
    
    try:
        from open_deep_research.rag_service import RAGService, ConfigurableRAGService
        print("✅ RAGService 导入成功")
    except ImportError as e:
        print(f"❌ RAGService 导入失败: {e}")
        return False
    
    try:
        from open_deep_research.document_loader import DocumentLoader, create_sample_documents
        print("✅ DocumentLoader 导入成功")
    except ImportError as e:
        print(f"❌ DocumentLoader 导入失败: {e}")
        return False
    
    try:
        from open_deep_research.rag_tool import create_rag_tools
        print("✅ RAG工具 导入成功")
    except ImportError as e:
        print(f"❌ RAG工具 导入失败: {e}")
        return False
    
    try:
        from open_deep_research.vector_generation_tool import create_vector_generation_tool
        print("✅ 向量生成工具 导入成功")
    except ImportError as e:
        print(f"❌ 向量生成工具 导入失败: {e}")
        return False
    
    return True

def test_configuration():
    """测试配置系统"""
    print("\n🔧 测试配置系统...")
    
    try:
        from open_deep_research.configuration import Configuration, EmbeddingProvider
        
        # 创建默认配置
        config = Configuration()
        print(f"✅ 默认配置创建成功")
        print(f"   - RAG启用: {config.rag_enabled}")
        print(f"   - 数据路径: {config.rag_data_path}")
        print(f"   - 嵌入提供商: {config.rag_embedding_provider}")
        print(f"   - 活跃集合: {config.rag_active_collections}")
        
        # 测试RAG配置
        config.rag_enabled = True
        config.rag_data_path = "./data"
        config.rag_active_collections = ["general", "test"]
        
        print(f"✅ RAG配置修改成功")
        print(f"   - RAG启用: {config.rag_enabled}")
        print(f"   - 活跃集合: {config.rag_active_collections}")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置测试失败: {e}")
        return False

def test_directory_structure():
    """测试目录结构"""
    print("\n🔧 测试目录结构...")
    
    try:
        # 检查数据目录
        data_path = Path("./data")
        if data_path.exists():
            print("✅ 数据目录存在")
            
            # 检查子目录
            subdirs = ["vectors/collections", "documents", "config", "embeddings"]
            for subdir in subdirs:
                subdir_path = data_path / subdir
                if subdir_path.exists():
                    print(f"✅ {subdir} 目录存在")
                else:
                    print(f"⚠️ {subdir} 目录不存在，正在创建...")
                    subdir_path.mkdir(parents=True, exist_ok=True)
                    print(f"✅ {subdir} 目录创建成功")
        else:
            print("⚠️ 数据目录不存在，正在创建...")
            data_path.mkdir(exist_ok=True)
            print("✅ 数据目录创建成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 目录结构测试失败: {e}")
        return False

def test_sample_documents():
    """测试示例文档创建"""
    print("\n🔧 测试示例文档创建...")
    
    try:
        from open_deep_research.document_loader import create_sample_documents
        
        # 创建示例文档
        docs_path = "./data/documents/general"
        create_sample_documents(docs_path)
        
        # 检查文档是否创建
        docs_path = Path(docs_path)
        if docs_path.exists():
            files = list(docs_path.glob("*.txt"))
            print(f"✅ 示例文档创建成功，共 {len(files)} 个文件")
            for file in files:
                print(f"   - {file.name}")
        else:
            print("❌ 示例文档目录不存在")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 示例文档创建失败: {e}")
        return False

async def test_rag_service():
    """测试RAG服务"""
    print("\n🔧 测试RAG服务...")
    
    try:
        from open_deep_research.rag_service import RAGService
        
        # 创建RAG服务
        test_db_path = "./data/vectors/collections/test"
        os.makedirs(test_db_path, exist_ok=True)
        
        rag_service = RAGService(test_db_path)
        
        if rag_service.is_available():
            print("✅ RAG服务初始化成功")
            
            # 测试添加文档
            test_docs = [
                "这是一个测试文档，用于验证RAG系统的基本功能。",
                "RAG（检索增强生成）是一种结合信息检索和文本生成的AI技术。",
                "ChromaDB是一个开源的向量数据库，专门用于存储和检索嵌入向量。"
            ]
            
            test_metadata = [
                {"source": "test1.txt", "type": "test"},
                {"source": "test2.txt", "type": "test"},
                {"source": "test3.txt", "type": "test"}
            ]
            
            success = rag_service.add_documents(test_docs, test_metadata, "test")
            if success:
                print("✅ 文档添加成功")
                
                # 测试检索
                results = await rag_service.search("RAG技术", "test", 2)
                if results:
                    print(f"✅ 检索成功，找到 {len(results)} 个结果")
                    for i, result in enumerate(results, 1):
                        print(f"   结果 {i}: {result['content'][:50]}...")
                        print(f"   相似度: {result['similarity']:.3f}")
                else:
                    print("⚠️ 检索未找到结果")
            else:
                print("❌ 文档添加失败")
                return False
        else:
            print("❌ RAG服务初始化失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ RAG服务测试失败: {e}")
        return False

async def test_configurable_rag():
    """测试可配置RAG服务"""
    print("\n🔧 测试可配置RAG服务...")
    
    try:
        from open_deep_research.configuration import Configuration
        from open_deep_research.rag_service import ConfigurableRAGService
        
        # 创建配置
        config = Configuration()
        config.rag_enabled = True
        config.rag_data_path = "./data"
        config.rag_active_collections = ["test"]  # 使用上面创建的测试集合
        
        # 创建可配置RAG服务
        configurable_rag = ConfigurableRAGService(config)
        
        if configurable_rag.is_available():
            print("✅ 可配置RAG服务初始化成功")
            
            active_collections = configurable_rag.get_active_collections()
            print(f"   活跃集合: {active_collections}")
            
            # 测试检索
            if active_collections:
                results = await configurable_rag.search("RAG", top_k=2)
                if results:
                    print(f"✅ 配置化检索成功，找到 {len(results)} 个结果")
                else:
                    print("⚠️ 配置化检索未找到结果")
            else:
                print("⚠️ 没有活跃集合")
        else:
            print("❌ 可配置RAG服务初始化失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 可配置RAG服务测试失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🚀 开始RAG系统基础功能测试\n")
    
    tests = [
        ("模块导入", test_imports),
        ("配置系统", test_configuration),
        ("目录结构", test_directory_structure),
        ("示例文档", test_sample_documents),
        ("RAG服务", test_rag_service),
        ("可配置RAG", test_configurable_rag),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"测试: {test_name}")
        print('='*50)
        
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            
            if result:
                print(f"✅ {test_name} 测试通过")
                passed += 1
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print(f"\n{'='*50}")
    print(f"测试总结: {passed}/{total} 通过")
    print('='*50)
    
    if passed == total:
        print("🎉 所有测试通过！RAG系统基础功能正常。")
        return True
    else:
        print("⚠️ 部分测试失败，请检查相关配置。")
        return False

if __name__ == "__main__":
    asyncio.run(main())
