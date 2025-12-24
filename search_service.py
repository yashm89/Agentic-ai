"""
============================================
LEVEL 3: LANGCHAIN AGENT
============================================

AGENT KYA HAI?
--------------
Agent = LLM + Tools + Decision Making

Normal Chain:
    User → Fixed Steps → Answer

Agent:
    User → Agent DECIDES → Which Tool? → Execute → Answer

PARTS OF AGENT:
1. LLM (Brain)         - Sochta hai kya karna hai
2. Tools (Haath)       - Kaam karte hain (Search, etc.)
3. Prompt (Instructions) - Agent ko guide karta hai
4. Agent Executor      - Sab coordinate karta hai

"""

import logging
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# LangChain imports
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

# ============================================
# LOGGING
# ============================================
logger = logging.getLogger("Agent")
logger.setLevel(logging.DEBUG)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s', datefmt='%H:%M:%S')
console_handler.setFormatter(formatter)
if not logger.handlers:
    logger.addHandler(console_handler)

logger.info("🤖 Level 3: LangChain Agent Starting...")

# ============================================
# API KEYS (From Environment Variables)
# ============================================
"""
SECURITY BEST PRACTICE:
- API keys ko code mein hardcode mat karo
- Environment variables use karo
- .env file mein store karo (gitignore mein add karo)
"""

# Load API keys from environment variables (NO HARDCODED VALUES!)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Validate that keys are present
if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in environment variables. Please set it in .env file")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables. Please set it in .env file")

# Set Tavily key in environment for LangChain tools
os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY

# ============================================
# LLM SETUP (Brain)
# ============================================
"""
LLM = Large Language Model
Ye agent ka "brain" hai jo:
1. User ka question samajhta hai
2. Decide karta hai konsa tool use karna hai
3. Tool ka output process karta hai
4. Final answer generate karta hai
"""

logger.info("🧠 Setting up LLM (Brain)...")
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    groq_api_key=GROQ_API_KEY,
    temperature=0.3
)
logger.info("✅ LLM ready!")

# ============================================
# TOOLS SETUP (Haath)
# ============================================
"""
TOOLS KYA HAIN?
---------------
Tools = Functions jo agent use kar sakta hai
Jaise insaan ke paas alag alag tools hote hain (hammer, screwdriver),
Agent ke paas bhi tools hote hain (search, calculator, etc.)

@tool decorator:
- Ye ek normal function ko "tool" bana deta hai
- Agent is function ko call kar sakta hai
- Docstring batata hai tool kya karta hai (IMPORTANT!)
"""

# Tool 1: Tavily Search (Web search)
logger.info("🔧 Setting up Tool 1: Tavily Search...")
search_tool = TavilySearchResults(
    max_results=3,
    search_depth="basic",
    include_answer=True
)

# Tool 2: DateTime Tool (Custom tool)
@tool
def get_current_datetime(query: str = "") -> str:
    """
    Get the current date and time. 
    Use this tool when user asks about today's date, current time, what day it is, current month, or current year.
    
    Args:
        query: Optional query string (not used, but required for tool compatibility)
    
    Returns:
        Current date and time in readable format
    """
    try:
        now = datetime.now()
        result = f"Today is {now.strftime('%A, %B %d, %Y')}. The current time is {now.strftime('%I:%M %p')}."
        logger.info(f"📅 DateTime Tool returned: {result}")
        return result
    except Exception as e:
        return f"Current date: {datetime.now()}"

# Tool 3: Calculator Tool (Custom tool)
@tool
def calculator(expression: str) -> str:
    """
    Perform mathematical calculations.
    Use this tool when user asks to calculate something.
    Input should be a mathematical expression like '2+2' or '10*5'.
    
    Args:
        expression: A mathematical expression to evaluate
    """
    try:
        # Safe evaluation of math expressions
        allowed_chars = set('0123456789+-*/.() ')
        if not all(c in allowed_chars for c in expression):
            return "Invalid expression. Only numbers and +, -, *, /, (, ) are allowed."
        
        result = eval(expression)
        return f"Result: {expression} = {result}"
    except Exception as e:
        return f"Error calculating: {str(e)}"

logger.info("✅ Tools ready!")

# List of all tools
tools = [search_tool, get_current_datetime, calculator]
logger.info(f"📦 Total tools: {len(tools)}")
for t in tools:
    logger.info(f"   - {t.name}: {t.description[:50]}...")

# ============================================
# PROMPT TEMPLATE (Instructions)
# ============================================
"""
PROMPT KYA HAI?
---------------
Prompt = Instructions for Agent
Ye batata hai agent ko:
1. Tu kaun hai
2. Kaise behave karna hai
3. Tools kab use karna hai

MessagesPlaceholder:
- "chat_history" = Previous conversations
- "agent_scratchpad" = Agent ki thinking/working
"""

logger.info("📝 Setting up Agent Prompt...")

prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful AI assistant with access to several tools.

Your available tools:
1. tavily_search_results_json - Search the web for current information
2. get_current_datetime - Get current date and time
3. calculator - Perform mathematical calculations

Instructions:
- Use tools when needed to answer questions accurately
- For factual questions about current events, use search tool
- For date/time questions, use datetime tool
- For math questions, use calculator tool
- Be helpful, concise, and friendly
- If you don't need a tool, answer directly from your knowledge
"""),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])

logger.info("✅ Prompt ready!")

# ============================================
# CREATE AGENT
# ============================================
"""
AGENT CREATION:
---------------
create_tool_calling_agent():
- LLM ko tools ke saath connect karta hai
- LLM decide karega konsa tool call karna hai
- Modern approach (tool calling)
"""

logger.info("🤖 Creating Agent...")
agent = create_tool_calling_agent(llm, tools, prompt)
logger.info("✅ Agent created!")

# ============================================
# AGENT EXECUTOR
# ============================================
"""
AGENT EXECUTOR KYA HAI?
-----------------------
Agent Executor = Agent ko run karta hai

Flow:
1. User input leta hai
2. Agent ko bhejta hai
3. Agent decide karta hai (tool use ya direct answer)
4. Agar tool use, toh tool call karta hai
5. Tool output agent ko wapas
6. Agent final answer banata hai
7. User ko return

verbose=True: Sab steps print karega (debugging ke liye)
handle_parsing_errors=True: Errors handle karega gracefully
"""

logger.info("⚙️ Creating Agent Executor...")
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,  # Shows agent's thinking
    handle_parsing_errors=True,
    max_iterations=5  # Maximum tool calls
)
logger.info("✅ Agent Executor ready!")

# ============================================
# MEMORY (Chat History)
# ============================================
chat_history = []

def clear_memory():
    """Clear chat history."""
    chat_history.clear()
    logger.info("🗑️ Memory cleared")

# ============================================
# MAIN FUNCTION
# ============================================
"""
GET_ANSWER FUNCTION:
--------------------
1. User ka question aata hai
2. Agent Executor ko bhejte hain
3. Agent decide karta hai:
   - Direct answer dein?
   - Search tool use karein?
   - Calculator use karein?
   - DateTime use karein?
4. Tool execute hota hai (agar zarurat ho)
5. Final answer return hota hai
"""

def get_answer(query: str) -> dict:
    """
    Main function - Agent processes the query.
    
    Args:
        query: User's question
        
    Returns:
        dict with 'answer' and 'sources'
    """
    
    logger.info("=" * 60)
    logger.info(f"🔍 USER QUERY: {query}")
    logger.info("=" * 60)
    
    if not query or not query.strip():
        return {'answer': "Please ask a question.", 'sources': []}
    
    try:
        # Run the agent
        logger.info("🤖 Agent is thinking...")
        
        result = agent_executor.invoke({
            "input": query,
            "chat_history": chat_history
        })
        
        # Safely get the answer
        if result is None:
            answer = "I couldn't process that request."
        elif isinstance(result, dict):
            answer = result.get("output", "I couldn't process that.")
        elif isinstance(result, str):
            answer = result
        else:
            answer = str(result)
        
        logger.info(f"✅ Agent Answer: {answer[:100] if answer else 'None'}...")
        
        # Update chat history (for context in next questions)
        chat_history.append(("human", query))
        chat_history.append(("ai", answer))
        
        # Keep only last 6 messages
        while len(chat_history) > 6:
            chat_history.pop(0)
        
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


# ============================================
# TEST
# ============================================
if __name__ == "__main__":
    print("\n🧪 Testing LangChain Agent...\n")
    
    # Test 1: Search
    print("Test 1: Search Question")
    result = get_answer("What is the capital of France?")
    print(f"Answer: {result['answer']}\n")
    
    # Test 2: DateTime
    print("Test 2: DateTime Question")
    result = get_answer("What is today's date?")
    print(f"Answer: {result['answer']}\n")
    
    # Test 3: Calculator
    print("Test 3: Math Question")
    result = get_answer("Calculate 25 * 4 + 10")
    print(f"Answer: {result['answer']}\n")
