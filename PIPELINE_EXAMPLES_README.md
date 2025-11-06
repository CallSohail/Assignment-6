# OpenWebUI Pipelines - Examples & Guide

This repository contains practical examples and use cases for OpenWebUI Pipelines.

## 📋 What's Included

### Example Pipelines

1. **`example_simple_pipeline.py`** - Basic filter pipeline
   - Shows inlet/outlet hooks
   - Demonstrates configuration with Valves
   - Modifies system messages and responses

2. **`example_advanced_pipeline.py`** - Function calling pipeline
   - Implements custom tools (time, search, calculator)
   - Shows how to handle tool calls
   - Demonstrates function execution

3. **`cost_tracking_pipeline.py`** - Production-ready cost tracker
   - Tracks token usage per user
   - Calculates estimated costs
   - Logs usage to JSONL file
   - Supports multiple models (GPT-4, GPT-3.5, Claude)

4. **`custom_rag_pipeline.py`** - RAG implementation
   - Document retrieval with embeddings
   - Semantic search with similarity scoring
   - Context injection into prompts
   - Supports multiple document formats

### Documentation

5. **`PIPELINE_USECASES.md`** - 150+ use case ideas
   - Categorized by industry and function
   - Implementation priority recommendations
   - Links to resources

## 🚀 Quick Start

### 1. Choose a Pipeline

Start with the simple pipeline to understand the basics:

```bash
cp example_simple_pipeline.py /path/to/your/pipelines/directory/
```

### 2. Install Dependencies

For the RAG pipeline:

```bash
pip install sentence-transformers faiss-cpu numpy
```

### 3. Configure in OpenWebUI

1. Navigate to **Admin Settings > Pipelines**
2. Your pipeline should appear in the list
3. Click to configure the Valves (settings)
4. Enable/disable as needed

### 4. Test It

Create a new chat and your pipeline will automatically process requests!

## 📖 Pipeline Types

### Filter Pipeline (`type = "filter"`)

Filters intercept and modify requests/responses:
- **inlet**: Runs BEFORE the LLM (modify input)
- **outlet**: Runs AFTER the LLM (modify output)

**Use cases:**
- Content moderation
- Translation
- Cost tracking
- Adding context (RAG)
- Rate limiting

### Pipe Pipeline (`type = "pipe"`)

Pipes completely handle the request:
- Replace or augment the LLM
- Route to different providers
- Custom logic for responses

**Use cases:**
- Multi-model routing
- Custom LLM providers (Anthropic, Cohere, etc.)
- Specialized agents

## 🎯 Common Patterns

### 1. Adding Context to Requests (RAG Pattern)

```python
async def inlet(self, body: dict, user: dict) -> dict:
    messages = body.get("messages", [])

    # Get user query
    query = messages[-1]["content"]

    # Retrieve relevant context
    context = self.retrieve_context(query)

    # Add as system message
    messages.insert(0, {
        "role": "system",
        "content": f"Context: {context}"
    })

    body["messages"] = messages
    return body
```

### 2. Modifying Responses

```python
async def outlet(self, body: dict, user: dict) -> dict:
    messages = body.get("messages", [])

    # Get last assistant message
    last_msg = messages[-1]

    if last_msg.get("role") == "assistant":
        # Modify the response
        last_msg["content"] = self.process_response(last_msg["content"])

    return body
```

### 3. Function Calling

```python
def get_tools(self) -> List[dict]:
    return [{
        "type": "function",
        "function": {
            "name": "my_function",
            "description": "What this function does",
            "parameters": {
                "type": "object",
                "properties": {
                    "param1": {
                        "type": "string",
                        "description": "Parameter description"
                    }
                },
                "required": ["param1"]
            }
        }
    }]
```

### 4. User-Specific Logic

```python
async def inlet(self, body: dict, user: dict) -> dict:
    user_id = user.get("id")
    user_email = user.get("email")
    is_admin = user.get("role") == "admin"

    # Different behavior for different users
    if is_admin:
        # Admin-specific logic
        pass
    else:
        # Regular user logic
        pass

    return body
```

## 🔧 Configuration with Valves

Valves are configurable parameters that can be changed from the UI:

```python
class Valves(BaseModel):
    # Will appear as toggles in UI
    enabled: bool = True

    # Will appear as text inputs
    api_key: str = ""
    custom_prompt: str = "You are a helpful assistant"

    # Will appear as number inputs
    max_tokens: int = 1000
    temperature: float = 0.7

    # Lists for multi-select
    allowed_models: List[str] = ["gpt-4", "gpt-3.5-turbo"]
```

## 📊 Testing & Debugging

### Enable Debug Logging

```python
async def inlet(self, body: dict, user: dict) -> dict:
    print(f"inlet:{__name__}")
    print(f"User: {user}")
    print(f"Body: {json.dumps(body, indent=2)}")
    return body
```

### Check Logs

```bash
docker logs -f pipelines
```

### Test Individual Components

```python
# In your pipeline
def test_retrieval(self, query: str):
    """Test document retrieval"""
    docs = self._retrieve_documents(query)
    for doc in docs:
        print(f"Similarity: {doc['similarity']:.2f}")
        print(f"Content: {doc['content'][:100]}...")
```

## 🛡️ Best Practices

### 1. Error Handling

Always wrap external calls in try-except:

```python
try:
    result = external_api_call()
except Exception as e:
    print(f"Error: {e}")
    # Return graceful fallback
    return body
```

### 2. Environment Variables

Use environment variables for secrets:

```python
import os

class Valves(BaseModel):
    api_key: str = ""

def __init__(self):
    self.valves = self.Valves(
        **{"api_key": os.getenv("MY_API_KEY", "")}
    )
```

### 3. Validation

Validate inputs before processing:

```python
async def inlet(self, body: dict, user: dict) -> dict:
    if not self.valves.enabled:
        return body

    messages = body.get("messages", [])
    if not messages:
        return body

    # Continue processing...
```

### 4. Performance

Cache expensive operations:

```python
def __init__(self):
    self.cache = {}

def get_embeddings(self, text: str):
    if text in self.cache:
        return self.cache[text]

    embedding = self.embedder.encode(text)
    self.cache[text] = embedding
    return embedding
```

## 🔐 Security Considerations

1. **Never use `eval()`** in production
2. **Validate user inputs** before processing
3. **Sanitize outputs** before returning
4. **Use environment variables** for secrets
5. **Implement rate limiting** for external APIs
6. **Log security events** for auditing

## 📦 Deployment

### Docker

```bash
docker run -d -p 9099:9099 \
  --add-host=host.docker.internal:host-gateway \
  -e PIPELINES_URLS="file:///app/custom_pipeline.py" \
  -v $(pwd)/cost_tracking_pipeline.py:/app/custom_pipeline.py \
  -v pipelines:/app/pipelines \
  --name pipelines \
  --restart always \
  ghcr.io/open-webui/pipelines:main
```

### Production Checklist

- [ ] Environment variables configured
- [ ] Error handling implemented
- [ ] Logging enabled
- [ ] Rate limiting configured
- [ ] Security reviewed
- [ ] Performance tested
- [ ] Documentation updated

## 🎓 Learning Path

### Beginner
1. Start with `example_simple_pipeline.py`
2. Modify the Valves configuration
3. Test inlet and outlet modifications
4. Add simple logging

### Intermediate
5. Implement `cost_tracking_pipeline.py`
6. Add custom function calling
7. Integrate external APIs
8. Implement user-specific logic

### Advanced
9. Build custom RAG pipeline
10. Implement multi-model routing
11. Create specialized agents
12. Build industry-specific solutions

## 💡 Use Case Selection Guide

### Start Here (High ROI)
1. **Cost Tracking** - Understand your expenses
2. **Rate Limiting** - Protect your resources
3. **Audit Logging** - Compliance and debugging
4. **Simple Function Calling** - Add useful tools

### Customer-Facing
5. **Translation** - Support multiple languages
6. **Content Moderation** - Safety and compliance
7. **RAG** - Domain-specific knowledge
8. **Response Enhancement** - Better answers

### Business Intelligence
9. **Analytics Dashboard** - Usage insights
10. **A/B Testing** - Optimize prompts
11. **Quality Scoring** - Monitor performance
12. **User Behavior Analysis** - Understand patterns

### Advanced Automation
13. **Multi-step Workflows** - Complex tasks
14. **Agent Orchestration** - Multiple AI agents
15. **Integration Hub** - Connect all your tools
16. **Custom LLM Routing** - Optimize for cost/quality

## 📚 Additional Resources

### Official Documentation
- [Pipelines GitHub](https://github.com/open-webui/pipelines)
- [OpenWebUI Docs](https://docs.openwebui.com)
- [Examples Directory](https://github.com/open-webui/pipelines/tree/main/examples)

### Community
- [GitHub Discussions](https://github.com/open-webui/pipelines/discussions)
- [Discord Server](https://discord.gg/5rJgQTnV4s)

### Related Tools
- [LangChain](https://langchain.com) - LLM framework
- [LlamaIndex](https://llamaindex.ai) - Data framework for LLMs
- [Sentence Transformers](https://sbert.net) - Embeddings
- [LiteLLM](https://litellm.ai) - LLM proxy

## 🤝 Contributing

Found a useful pipeline pattern? Share it with the community!

1. Create your pipeline
2. Test thoroughly
3. Document clearly
4. Submit a PR to the main repository

## 📄 License

MIT License - feel free to use these examples in your projects!

---

**Happy Pipeline Building! 🚀**

For questions or issues, please open an issue in the repository or ask in the community Discord.
