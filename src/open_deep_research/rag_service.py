"""
RAG服务模块
创建时间: 2025-01-15
依赖: chromadb, configuration
描述: 提供基于ChromaDB的向量检索服务，支持文档存储和检索
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import json
import hashlib
import os
from pathlib import Path

from .configuration import Configuration, RAGRetrievalConfig


class RAGService:
    """RAG服务 - 封装ChromaDB操作"""
    
    def __init__(self, db_path: str = "./chroma_db"):
        """
        初始化RAG服务
        
        Args:
            db_path: ChromaDB数据库路径
        """
        self.db_path = db_path
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """初始化ChromaDB客户端"""
        try:
            # 确保目录存在
            os.makedirs(self.db_path, exist_ok=True)
            
            self.client = chromadb.PersistentClient(
                path=self.db_path,
                settings=Settings(anonymized_telemetry=False)
            )
            print(f"✅ ChromaDB客户端初始化成功: {self.db_path}")
        except Exception as e:
            print(f"❌ ChromaDB初始化失败: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """检查RAG服务是否可用"""
        return self.client is not None
    
    async def search(
        self, 
        query: str, 
        collection_name: Optional[str] = None,
        top_k: int = 5
    ) -> List[Dict]:
        """
        向量检索
        
        Args:
            query: 检索查询
            collection_name: 集合名称，None表示搜索默认集合
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        if not self.is_available():
            return []
        
        try:
            # 获取或创建集合
            if collection_name:
                try:
                    collection = self.client.get_collection(collection_name)
                except Exception:
                    # 集合不存在，返回空结果
                    print(f"⚠️ 集合 {collection_name} 不存在")
                    return []
            else:
                # 使用默认集合
                collections = self.client.list_collections()
                if not collections:
                    print("⚠️ 没有可用的集合")
                    return []
                collection = collections[0]
            
            # 执行检索
            results = collection.query(
                query_texts=[query],
                n_results=top_k
            )
            
            # 格式化结果
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i] if results['metadatas'][0] else {}
                    distance = results['distances'][0][i] if results['distances'][0] else 0
                    
                    formatted_results.append({
                        'content': doc,
                        'metadata': metadata,
                        'collection': collection_name or collection.name,
                        'distance': distance,
                        'similarity': 1 - distance  # 转换为相似度
                    })
            
            return formatted_results
            
        except Exception as e:
            print(f"❌ RAG检索失败: {e}")
            return []
    
    def add_documents(
        self, 
        documents: List[str], 
        metadatas: List[Dict],
        collection_name: str = "default"
    ) -> bool:
        """
        添加文档到向量库
        
        Args:
            documents: 文档内容列表
            metadatas: 文档元数据列表
            collection_name: 集合名称
            
        Returns:
            是否成功
        """
        if not self.is_available():
            return False
        
        try:
            # 获取或创建集合
            collection = self.client.get_or_create_collection(collection_name)
            
            # 生成文档ID
            ids = []
            for i, doc in enumerate(documents):
                # 使用文档内容和索引生成唯一ID
                content_hash = hashlib.md5(f"{doc}_{i}".encode()).hexdigest()
                ids.append(content_hash)
            
            # 添加文档
            collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            
            print(f"✅ 成功添加 {len(documents)} 个文档到集合 {collection_name}")
            return True
            
        except Exception as e:
            print(f"❌ 添加文档失败: {e}")
            return False
    
    def get_collection_info(self, collection_name: str) -> Optional[Dict]:
        """
        获取集合信息
        
        Args:
            collection_name: 集合名称
            
        Returns:
            集合信息字典
        """
        if not self.is_available():
            return None
        
        try:
            collection = self.client.get_collection(collection_name)
            count = collection.count()
            
            return {
                'name': collection_name,
                'count': count,
                'metadata': collection.metadata or {}
            }
        except Exception as e:
            print(f"❌ 获取集合信息失败: {e}")
            return None
    
    def list_collections(self) -> List[str]:
        """
        列出所有集合
        
        Returns:
            集合名称列表
        """
        if not self.is_available():
            return []
        
        try:
            collections = self.client.list_collections()
            return [col.name for col in collections]
        except Exception as e:
            print(f"❌ 列出集合失败: {e}")
            return []
    
    def delete_collection(self, collection_name: str) -> bool:
        """
        删除集合
        
        Args:
            collection_name: 集合名称
            
        Returns:
            是否成功
        """
        if not self.is_available():
            return False
        
        try:
            self.client.delete_collection(collection_name)
            print(f"✅ 成功删除集合: {collection_name}")
            return True
        except Exception as e:
            print(f"❌ 删除集合失败: {e}")
            return False


class ConfigurableRAGService:
    """可配置的RAG服务"""
    
    def __init__(self, config: Configuration):
        """
        初始化可配置RAG服务
        
        Args:
            config: 配置对象
        """
        self.config = config
        self.data_path = Path(config.rag_data_path)
        self.vectors_path = self.data_path / "vectors" / "collections"
        self.retrieval_config = config.rag_retrieval_config
        
        # 活跃集合的客户端缓存
        self.clients = {}
        self._initialize_active_collections()
    
    def _initialize_active_collections(self):
        """初始化活跃集合的客户端"""
        for collection_name in self.config.rag_active_collections:
            collection_path = self.vectors_path / collection_name
            
            if collection_path.exists():
                try:
                    service = RAGService(str(collection_path))
                    if service.is_available():
                        self.clients[collection_name] = service
                        print(f"✅ 初始化RAG集合: {collection_name}")
                except Exception as e:
                    print(f"❌ 初始化集合 {collection_name} 失败: {e}")
    
    def is_available(self) -> bool:
        """检查RAG服务是否可用"""
        return len(self.clients) > 0
    
    def get_active_collections(self) -> List[str]:
        """获取活跃集合列表"""
        return list(self.clients.keys())
    
    async def search(
        self, 
        query: str, 
        collection_names: Optional[List[str]] = None,
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None
    ) -> List[Dict]:
        """
        配置化向量检索
        
        Args:
            query: 检索查询
            collection_names: 指定搜索的集合列表
            top_k: 返回结果数量
            similarity_threshold: 相似度阈值
            
        Returns:
            检索结果列表
        """
        if not self.is_available():
            return []
        
        # 使用配置参数
        top_k = top_k or self.retrieval_config.default_top_k
        similarity_threshold = similarity_threshold or self.retrieval_config.similarity_threshold
        
        # 确定要搜索的集合
        if collection_names:
            search_collections = [name for name in collection_names if name in self.clients]
        else:
            search_collections = list(self.clients.keys())
        
        if not search_collections:
            return []
        
        all_results = []
        
        # 在每个集合中搜索
        for collection_name in search_collections:
            try:
                service = self.clients[collection_name]
                results = await service.search(query, collection_name, top_k)
                
                # 应用相似度阈值过滤
                filtered_results = [
                    result for result in results 
                    if result['similarity'] >= similarity_threshold
                ]
                
                # 限制内容长度
                for result in filtered_results:
                    content = result['content']
                    if len(content) > self.retrieval_config.max_content_length:
                        result['content'] = content[:self.retrieval_config.max_content_length] + "..."
                    
                    # 可选包含元数据
                    if not self.retrieval_config.include_metadata:
                        result.pop('metadata', None)
                
                all_results.extend(filtered_results)
                        
            except Exception as e:
                print(f"❌ 检索集合 {collection_name} 失败: {e}")
                continue
        
        # 按相似度排序并返回top_k
        all_results.sort(key=lambda x: x['similarity'], reverse=True)
        return all_results[:top_k]


# 全局RAG服务实例
_rag_service = None
_configurable_rag_service = None


def get_rag_service(db_path: str = None) -> RAGService:
    """获取RAG服务实例"""
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService(db_path or "./chroma_db")
    return _rag_service


def get_configurable_rag_service(config: Configuration = None) -> ConfigurableRAGService:
    """获取可配置RAG服务实例"""
    global _configurable_rag_service
    if _configurable_rag_service is None or config is not None:
        _configurable_rag_service = ConfigurableRAGService(config)
    return _configurable_rag_service
