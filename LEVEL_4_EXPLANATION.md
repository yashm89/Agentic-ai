# 🚀 Level 4: LangGraph Agent - Complete Guide

## 📚 Kya Seekha?

### **LangGraph vs LangChain Agent**

| Feature | Level 3 (LangChain) | Level 4 (LangGraph) |
|---------|---------------------|---------------------|
| **State Management** | ❌ No | ✅ Yes (TypedDict) |
| **Visual Graph** | ❌ No | ✅ Yes |
| **Conditional Routing** | ⚠️ Limited | ✅ Full Control |
| **Loops/Retries** | ❌ No | ✅ Yes |
| **Debugging** | ❌ Hard | ✅ Easy (visual) |
| **Complex Flows** | ❌ Difficult | ✅ Easy |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│              START                       │
└──────────────────┬──────────────────────┘
                   ↓
        ┌──────────────────┐
        │   ROUTER NODE    │ ← Decision Maker
        │  (router_node)   │
        └────────┬─────────┘
                 ↓
        ┌────────┴────────┐
        ↓                 ↓
┌───────────────┐  ┌──────────────┐
│ SEARCH NODE   │  │ DIRECT NODE  │
│ (search_node) │  │ (direct_...) │
└───────┬───────┘  └──────┬───────┘
        ↓                  ↓
┌───────────────┐  ┌──────────────┐
│  TOOLS NODE   │  │              │
│ (ToolNode)    │  │              │
└───────┬───────┘  └──────┬───────┘
        └────────┬─────────┘
                 ↓
        ┌──────────────────┐
        │   ANSWER NODE    │
        │  (answer_node)   │
        └────────┬─────────┘
                 ↓
        ┌──────────────────┐
        │        END         │
        └───────────────────┘
```

---

## 🔑 Key Concepts

### **1. State (GraphState)**
```python
class GraphState(TypedDict):
    messages: list          # Chat history
    search_needed: bool     # Decision flag
    search_results: str    # Search data
    final_answer: str      # Final output
```
- **Kya hai?** Data jo sab nodes share karte hain
- **Kyun?** State management ke liye

### **2. Nodes (Functions)**
```python
def router_node(state) -> Literal["search", "direct_answer"]:
    # Decision logic
    return "search" or "direct_answer"
```
- **Kya hai?** Functions jo state process karte hain
- **Kyun?** Modular code, easy to debug

### **3. Edges (Connections)**
```python
graph.add_edge("search", "tools")
graph.add_conditional_edges("router", router_node, {...})
```
- **Kya hai?** Nodes ko connect karta hai
- **Kyun?** Flow control ke liye

### **4. Conditional Edges**
```python
graph.add_conditional_edges(
    "router",
    router_node,  # Decision function
    {
        "search": "search",
        "direct_answer": "direct_answer"
    }
)
```
- **Kya hai?** Dynamic routing based on conditions
- **Kyun?** Smart decision making

---

## 🎯 Router Logic

**Router Node** decide karta hai:
- **Search** → Current events, latest info, specific data
- **Direct Answer** → General knowledge

**Keywords for Search:**
- "latest", "current", "today", "now"
- "price", "weather", "news"
- "who is", "what is the"

---

## 📊 Flow Example

**Query:** "Who is the PM of India?"

```
1. START
   ↓
2. Router Node
   - Sees "who is" → Decision: SEARCH
   ↓
3. Search Node
   - Calls LLM with tools
   ↓
4. Tools Node
   - Executes Tavily search
   ↓
5. Answer Node
   - Formats final answer
   ↓
6. END
```

---

## 🆚 Comparison

### **Level 3 (Simple)**
```python
agent = create_tool_calling_agent(llm, tools, prompt)
result = agent_executor.invoke({"input": query})
```
- ✅ Simple
- ❌ No state
- ❌ Hard to debug

### **Level 4 (Advanced)**
```python
graph = StateGraph(GraphState)
graph.add_node("router", router_node)
graph.add_conditional_edges("router", ...)
app = graph.compile()
result = app.invoke(state)
```
- ✅ State management
- ✅ Visual graph
- ✅ Easy debugging
- ✅ Complex flows

---

## 🎓 Learning Outcomes

1. ✅ **State Management** - TypedDict, state sharing
2. ✅ **Graph Construction** - Nodes, edges, conditional routing
3. ✅ **Decision Making** - Router logic
4. ✅ **Tool Integration** - ToolNode usage
5. ✅ **Memory** - Checkpointer for persistence

---

## 🚀 Next Steps

- **Level 5:** RAG (Document Q&A)
- **Level 6:** Streaming Responses
- **Level 7:** Deployment

---

## 🧪 Test Queries

1. **Search Query:** "Who is the PM of India?"
2. **Direct Query:** "What is 2+2?"
3. **Mixed:** "What is AI and who created ChatGPT?"

---

**Congratulations! Level 4 Complete! 🎉**

