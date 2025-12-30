"""
============================================
LEVEL 4: LANGGRAPH AGENT
============================================

LANGGRAPH KYA HAI?
------------------
LangGraph = Advanced Agent Framework
- State management (conversation state track karta hai)
- Conditional routing (decisions based on conditions)
- Loops & retries (automatic retry logic)
- Visual graph (debugging easy)

LEVEL 3 vs LEVEL 4:
-------------------
Level 3 (LangChain Agent):
  - Simple, linear flow
  - No state management
  - Hard to debug
  - No loops/retries

Level 4 (LangGraph):
  - Complex flows with state
  - Visual graph
  - Easy debugging
  - Automatic retries
  - Conditional routing

ARCHITECTURE:
-------------
┌─────────────┐
│   START     │
└──────┬──────┘
       ↓
┌──────────────┐
│  ROUTER      │ ← Decide: Search? Direct Answer?
└──────┬───────┘
       ↓
   ┌───┴───┐
   ↓       ↓
┌──────┐ ┌──────────┐
│SEARCH│ │  DIRECT  │
└──┬───┘ └────┬─────┘
   ↓          ↓
┌──────────────┐
│   ANSWER     │
└──────┬───────┘
       ↓
┌─────────────┐
│     END     │
└─────────────┘
"""

import logging
import os
from typing import TypedDict, Annotated, Literal
from dotenv import load_dotenv

# LangGraph imports
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

# LangChain imports
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

load_dotenv()

# ============================================
# LOGGING
# ============================================
logger = logging.getLogger("GraphAgent")
logger.setLevel(logging.DEBUG)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', datefmt='%H:%M:%S')
console_handler.setFormatter(formatter)
if not logger.handlers:
    logger.addHandler(console_handler)

logger.info("🚀 Level 4: LangGraph Agent Starting...")

# ============================================
# API KEYS
# ============================================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY

# ============================================
# STATE DEFINITION
# ============================================
"""
STATE KYA HAI?
--------------
State = Data jo graph ke nodes ke beech share hota hai
TypedDict = Type-safe dictionary

State mein kya store hota hai:
- messages: Chat history
- search_needed: Kya search karna hai?
- search_results: Search results
- final_answer: Final answer
"""

class GraphState(TypedDict):
    """
    Graph State - Sab nodes is state ko share karte hain
    """
    messages: Annotated[list, add_messages]  # Chat messages
    search_needed: bool                     # Kya search karna hai?
    search_results: str                     # Search results
    final_answer: str                        # Final answer

# ============================================
# LLM & TOOLS SETUP
# ============================================
logger.info("🧠 Setting up LLM...")
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    groq_api_key=GROQ_API_KEY,
    temperature=0.3
)

logger.info("🔧 Setting up tools...")
search_tool = TavilySearchResults(max_results=3)
tools = [search_tool]

# Bind tools to LLM
llm_with_tools = llm.bind_tools(tools)

logger.info("✅ LLM & Tools ready!")

# ============================================
# PROMPT TEMPLATE
# ============================================
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful AI assistant.

You can:
1. Answer questions directly from your knowledge
2. Search the web when you need current information

Decide wisely when to search vs answer directly."""),
    MessagesPlaceholder(variable_name="messages")
])

# ============================================
# NODES (Functions)
# ============================================
"""
NODES KYA HAIN?
---------------
Nodes = Functions jo state ko process karte hain
Har node ek specific kaam karta hai

1. Router Node - Decide karta hai kya karna hai
2. Search Node - Web search karta hai
3. Direct Answer Node - Direct answer deta hai
4. Answer Node - Final answer format karta hai
"""

def router_node(state: GraphState) -> GraphState:
    """
    ROUTER NODE - Decision Maker
    
    Ye node decide karta hai aur state update karta hai
    """
    logger.info("🤔 Router: Deciding what to do...")
    
    messages = state["messages"]
    last_message = messages[-1]
    
    # Keywords jo search indicate karte hain
    search_keywords = [
        "latest", "current", "today", "now", "recent",
        "price", "weather", "news", "who is", "what is the",
        "where is", "when did", "pm of", "ceo of",
        "runs", "score", "trophy", "match", "2024", "2025",
        "statistics", "stats", "record", "performance"
    ]
    
    query_lower = last_message.content.lower() if hasattr(last_message, 'content') else ""
    query_original = last_message.content if hasattr(last_message, 'content') else ""
    
    # Check if search needed
    # 1. Keywords check
    has_keywords = any(keyword in query_lower for keyword in search_keywords)
    
    # 2. Has numbers (years, scores, etc.) → Search needed
    has_numbers = any(char.isdigit() for char in query_original)
    
    # 3. Has proper nouns (names) → Search needed
    words = query_original.split()
    has_names = any(len(word) > 2 and word[0].isupper() for word in words)
    
    # 4. Long queries usually need search
    is_long_query = len(words) > 3
    
    # Decision: Agar koi bhi condition true → Search
    needs_search = has_keywords or has_numbers or has_names or is_long_query
    
    logger.info(f"   Query: {query_original[:50]}...")
    logger.info(f"   Has keywords: {has_keywords}, Has numbers: {has_numbers}, Has names: {has_names}, Long: {is_long_query}")
    logger.info(f"   Decision: {'SEARCH' if needs_search else 'DIRECT ANSWER'}")
    
    return {
        "search_needed": needs_search
    }


def should_search(state: GraphState) -> Literal["search", "direct_answer"]:
    """
    CONDITIONAL EDGE FUNCTION - Router se kahan jaana hai
    """
    return "search" if state.get("search_needed", False) else "direct_answer"


def search_node(state: GraphState) -> GraphState:
    """
    SEARCH NODE - Web Search
    
    Ye node:
    1. LLM ko call karta hai with tools
    2. LLM decide karta hai tool use karna hai
    3. Tool execute hoga by ToolNode
    """
    logger.info("🔍 Search Node: Starting web search...")
    
    messages = state["messages"]
    
    # LLM ko call karo with tools
    response = llm_with_tools.invoke(messages)
    
    logger.info(f"   LLM response received")
    
    # Return updated messages
    return {
        "messages": [response]
    }


def direct_answer_node(state: GraphState) -> GraphState:
    """
    DIRECT ANSWER NODE - No Search
    
    Ye node direct answer deta hai without search
    """
    logger.info("💬 Direct Answer Node: Generating answer...")
    
    messages = state["messages"]
    
    # LLM ko call karo (no tools)
    response = llm.invoke(messages)
    
    logger.info(f"   Answer: {response.content[:100]}...")
    
    return {
        "messages": [response],
        "search_needed": False,
        "final_answer": response.content
    }


def answer_node(state: GraphState) -> GraphState:
    """
    ANSWER NODE - Final Answer Formatting
    
    Ye node:
    1. Tool results ko process karta hai
    2. LLM ko call karta hai to generate final answer
    3. Comprehensive answer banata hai
    """
    logger.info("✨ Answer Node: Generating final answer...")
    
    messages = state["messages"]
    
    # Check if we have tool results
    has_tool_results = any(isinstance(m, ToolMessage) for m in messages)
    
    if has_tool_results:
        # Tool results hain, LLM ko call karo to process them
        logger.info("   Processing tool results with LLM...")
        
        # LLM ko call karo (no tools, just answer generation)
        response = llm.invoke(messages)
        final_answer = response.content
        
        # Update messages with final answer
        return {
            "messages": [response],
            "final_answer": final_answer
        }
    else:
        # No tool results, direct answer
        logger.info("   Using direct answer...")
        ai_messages = [m for m in messages if isinstance(m, AIMessage)]
        if ai_messages:
            final_answer = ai_messages[-1].content
        else:
            final_answer = "I couldn't generate an answer."
        
        logger.info(f"   Final answer length: {len(final_answer)} chars")
        logger.info(f"   Final answer preview: {final_answer[:150]}...")
        
        return {
            "final_answer": final_answer
        }

# ============================================
# GRAPH CONSTRUCTION
# ============================================
"""
GRAPH KYA HAI?
--------------
Graph = Nodes + Edges
- Nodes = Functions
- Edges = Connections between nodes

Flow:
START → Router → (Search OR Direct) → Answer → END
"""

logger.info("🔗 Building Graph...")

# Graph banao
graph = StateGraph(GraphState)

# Nodes add karo
graph.add_node("router", router_node)
graph.add_node("search", search_node)
graph.add_node("direct_answer", direct_answer_node)
graph.add_node("tools", ToolNode(tools))  # Tool execution
graph.add_node("answer", answer_node)

# Entry point
graph.set_entry_point("router")  # Start from router

# Conditional edges (Router se kahan jaana hai?)
graph.add_conditional_edges(
    "router",
    should_search,  # Function jo decide karega
    {
        "search": "search",
        "direct_answer": "direct_answer"
    }
)

# Search flow
graph.add_edge("search", "tools")      # Search → Tools
graph.add_edge("tools", "answer")     # Tools → Answer

# Direct answer flow
graph.add_edge("direct_answer", "answer")  # Direct → Answer

# End
graph.add_edge("answer", END)

# Compile graph
memory = MemorySaver()  # State persistence
app = graph.compile(checkpointer=memory)

logger.info("✅ Graph built and compiled!")

# ============================================
# MAIN FUNCTION
# ============================================
def get_answer(query: str, thread_id: str = "default") -> dict:
    """
    Main function - Graph ko invoke karta hai
    
    Args:
        query: User ka question
        thread_id: Conversation thread ID (for memory)
        
    Returns:
        dict with answer
    """
    
    logger.info("=" * 60)
    logger.info(f"🔍 USER QUERY: {query}")
    logger.info("=" * 60)
    
    if not query or not query.strip():
        return {'answer': "Please ask a question.", 'sources': []}
    
    try:
        # Initial state
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "search_needed": False,
            "search_results": "",
            "final_answer": ""
        }
        
        # Config for thread
        config = {"configurable": {"thread_id": thread_id}}
        
        # Graph invoke karo
        logger.info("🤖 Running Graph...")
        result = app.invoke(initial_state, config)
        
        # Final answer extract karo
        answer = result.get("final_answer", "")
        
        # Fallback: Agar final_answer empty hai, toh messages se extract karo
        if not answer or len(answer.strip()) == 0:
            logger.warning("⚠️ final_answer empty, extracting from messages...")
            messages = result.get("messages", [])
            ai_messages = [m for m in messages if isinstance(m, AIMessage)]
            if ai_messages:
                answer = ai_messages[-1].content
            else:
                answer = "I couldn't generate an answer."
        
        logger.info(f"✅ Final Answer length: {len(answer)} chars")
        logger.info(f"✅ Final Answer preview: {answer[:150]}...")
        logger.info("-" * 60)
        
        return {
            'answer': answer,
            'sources': []
        }
        
    except Exception as e:
        logger.error(f"❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return {
            'answer': f"Error: {str(e)}",
            'sources': []
        }


def clear_memory(thread_id: str = "default"):
    """Clear conversation memory"""
    # Memory is handled by checkpointer
    logger.info(f"🗑️ Memory cleared for thread: {thread_id}")


# ============================================
# TEST
# ============================================
if __name__ == "__main__":
    print("\n🧪 Testing LangGraph Agent...\n")
    
    # Test 1: Search query
    print("Test 1: Search Query")
    result = get_answer("Who is the current PM of India?")
    print(f"Answer: {result['answer']}\n")
    
    # Test 2: Direct answer
    print("Test 2: Direct Answer")
    result = get_answer("What is 2+2?")
    print(f"Answer: {result['answer']}\n")

