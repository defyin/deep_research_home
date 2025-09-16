#!/bin/bash
# Gemini转发节点测试脚本
# 功能：使用curl POST测试转发节点的gemini-2.5-flash模型
# 创建时间：2025-01-15
# 依赖说明：测试转发节点返回的数据格式并分析兼容性

PROXY_BASE_URL="https://xiaoai.plus/v1"
API_KEY="sk-EbsK7TIUvhjvUkNTNX9gW8RGD0gDHDPTBOknSuy57SkOkOhE"

echo "🧪 开始Gemini转发节点测试"
echo "============================================================"

# 创建结果文件
RESULT_FILE="gemini_proxy_analysis.md"
echo "# Gemini转发节点测试分析报告" > $RESULT_FILE
echo "" >> $RESULT_FILE
echo "**测试时间**: $(date)" >> $RESULT_FILE
echo "**转发节点**: $PROXY_BASE_URL" >> $RESULT_FILE
echo "**API密钥**: ${API_KEY:0:20}..." >> $RESULT_FILE
echo "" >> $RESULT_FILE

# 测试1：使用OpenAI格式请求gemini-2.5-flash
echo "🔧 测试1：使用OpenAI格式请求gemini-2.5-flash"
echo "## 测试1：OpenAI格式请求gemini-2.5-flash" >> $RESULT_FILE
echo "" >> $RESULT_FILE

GEMINI_PAYLOAD='{
  "model": "gemini-2.5-flash",
  "messages": [
    {
      "role": "user",
      "content": "Hello, this is a test message for Gemini model."
    }
  ],
  "max_tokens": 100,
  "temperature": 0.7
}'

echo "📤 请求URL: $PROXY_BASE_URL/chat/completions"
echo "📤 请求体: $GEMINI_PAYLOAD"
echo ""

echo "### 请求信息" >> $RESULT_FILE
echo "- **URL**: $PROXY_BASE_URL/chat/completions" >> $RESULT_FILE
echo "- **方法**: POST" >> $RESULT_FILE
echo "- **请求体**:" >> $RESULT_FILE
echo '```json' >> $RESULT_FILE
echo "$GEMINI_PAYLOAD" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "" >> $RESULT_FILE

# 执行请求并保存响应
GEMINI_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}\nTIME_TOTAL:%{time_total}" \
  -X POST "$PROXY_BASE_URL/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d "$GEMINI_PAYLOAD")

echo "📥 Gemini响应:"
echo "$GEMINI_RESPONSE"
echo ""

echo "### 响应结果" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "$GEMINI_RESPONSE" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "" >> $RESULT_FILE

echo "============================================================"

# 测试2：尝试不同的模型名称格式
echo "🔧 测试2：尝试不同的Gemini模型名称格式"
echo "## 测试2：不同模型名称格式测试" >> $RESULT_FILE
echo "" >> $RESULT_FILE

MODELS=("gemini-2.5-flash" "google/gemini-2.5-flash" "gemini-1.5-flash" "gemini-pro" "models/gemini-2.5-flash" "gpt-3.5-turbo")

for MODEL in "${MODELS[@]}"; do
    echo "🧪 测试模型: $MODEL"
    
    MODEL_PAYLOAD="{
      \"model\": \"$MODEL\",
      \"messages\": [
        {
          \"role\": \"user\",
          \"content\": \"Test message for $MODEL\"
        }
      ],
      \"max_tokens\": 50
    }"
    
    MODEL_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" \
      -X POST "$PROXY_BASE_URL/chat/completions" \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer $API_KEY" \
      -d "$MODEL_PAYLOAD")
    
    echo "   响应: ${MODEL_RESPONSE:0:200}..."
    echo ""
    
    echo "### 模型: $MODEL" >> $RESULT_FILE
    echo '```' >> $RESULT_FILE
    echo "$MODEL_RESPONSE" >> $RESULT_FILE
    echo '```' >> $RESULT_FILE
    echo "" >> $RESULT_FILE
done

echo "============================================================"

# 测试3：尝试Google Gemini API原生格式
echo "🔧 测试3：尝试Google Gemini API原生格式"
echo "## 测试3：Google Gemini API原生格式" >> $RESULT_FILE
echo "" >> $RESULT_FILE

GOOGLE_PAYLOAD='{
  "contents": [
    {
      "parts": [
        {
          "text": "Hello, this is a test using Google Gemini API format."
        }
      ]
    }
  ],
  "generationConfig": {
    "maxOutputTokens": 100,
    "temperature": 0.7
  }
}'

echo "📤 Google格式请求URL: $PROXY_BASE_URL/v1beta/models/gemini-2.5-flash:generateContent"
echo "📤 Google格式请求体: $GOOGLE_PAYLOAD"
echo ""

echo "### Google原生格式请求" >> $RESULT_FILE
echo "- **URL**: $PROXY_BASE_URL/v1beta/models/gemini-2.5-flash:generateContent" >> $RESULT_FILE
echo "- **请求体**:" >> $RESULT_FILE
echo '```json' >> $RESULT_FILE
echo "$GOOGLE_PAYLOAD" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "" >> $RESULT_FILE

GOOGLE_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" \
  -X POST "$PROXY_BASE_URL/v1beta/models/gemini-2.5-flash:generateContent" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d "$GOOGLE_PAYLOAD")

echo "📥 Google格式响应:"
echo "$GOOGLE_RESPONSE"
echo ""

echo "### Google格式响应" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "$GOOGLE_RESPONSE" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "" >> $RESULT_FILE

echo "============================================================"

# 测试4：获取成功的OpenAI格式响应作为对照
echo "🔧 测试4：获取OpenAI标准格式响应（对照组）"
echo "## 测试4：OpenAI标准格式对照" >> $RESULT_FILE
echo "" >> $RESULT_FILE

OPENAI_PAYLOAD='{
  "model": "gpt-3.5-turbo",
  "messages": [
    {
      "role": "user",
      "content": "Hello, this is a test message."
    }
  ],
  "max_tokens": 50
}'

echo "📤 OpenAI格式请求: gpt-3.5-turbo"

OPENAI_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" \
  -X POST "$PROXY_BASE_URL/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d "$OPENAI_PAYLOAD")

echo "📥 OpenAI格式响应:"
echo "$OPENAI_RESPONSE"
echo ""

echo "### OpenAI成功响应格式" >> $RESULT_FILE
echo '```json' >> $RESULT_FILE
echo "$OPENAI_RESPONSE" >> $RESULT_FILE
echo '```' >> $RESULT_FILE
echo "" >> $RESULT_FILE

echo "============================================================"

# 生成分析报告
echo "📊 生成分析报告..."

echo "## 分析结论" >> $RESULT_FILE
echo "" >> $RESULT_FILE
echo "### 1. 转发节点兼容性分析" >> $RESULT_FILE
echo "- 转发节点是否识别gemini-2.5-flash模型名称" >> $RESULT_FILE
echo "- 返回的错误信息格式分析" >> $RESULT_FILE
echo "- 与OpenAI标准格式的差异对比" >> $RESULT_FILE
echo "" >> $RESULT_FILE

echo "### 2. 数据格式差异" >> $RESULT_FILE
echo "- **OpenAI格式**: 使用 \`chat/completions\` 端点" >> $RESULT_FILE
echo "- **Google格式**: 使用 \`generateContent\` 端点" >> $RESULT_FILE
echo "- **请求体结构**: messages vs contents/parts" >> $RESULT_FILE
echo "- **响应体结构**: choices vs candidates" >> $RESULT_FILE
echo "" >> $RESULT_FILE

echo "### 3. 适配建议" >> $RESULT_FILE
echo "- 转发节点是否需要特殊配置" >> $RESULT_FILE
echo "- LangChain集成的最佳实践" >> $RESULT_FILE
echo "- 可能的解决方案和替代方案" >> $RESULT_FILE
echo "" >> $RESULT_FILE

echo "📁 测试完成！详细分析报告已保存到: $RESULT_FILE"
echo ""
echo "🔍 关键发现预览:"
echo "1. 检查转发节点是否支持Gemini模型名称"
echo "2. 分析返回的错误格式和原因"
echo "3. 对比标准API格式差异"
echo "4. 提供适配的最佳实践建议"
