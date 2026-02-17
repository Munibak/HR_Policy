"""
SmartHR Agent Engine
Uses LangGraph for modern agentic workflow with tools.
"""
from langgraph.prebuilt import create_react_agent
from langchain_ollama import ChatOllama
from backend.agent_tools import ALL_TOOLS
from typing import Dict, Any

def get_agent(model_name: str = "llama3.2", temperature: float = 0.3):
    """
    Creates an agent with tools using LangGraph's create_react_agent.
    """
    import os
    # Use environment variable for Docker compatibility
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    llm = ChatOllama(
        model=model_name,
        temperature=temperature,
        base_url=ollama_url
    )
    
    # Create ReAct agent with LangGraph
    agent = create_react_agent(llm, ALL_TOOLS)
    
    return agent

def generate_agent_response(query: str, chat_history: str = "", model_name: str = "llama3.2", temperature: float = 0.3) -> Dict[str, Any]:
    """
    Generate a response using the agent with tools.
    """
    # VALIDATION: 1b model is too small for agent mode
    if "1b" in model_name.lower():
        return {
            "result": f"""⚠️ **Agent Mode Not Available with {model_name}**

The {model_name} model is too small to reliably use tools. 

**Please either:**
1. Disable "Agent Mode" in the sidebar (for basic Q&A), OR
2. Switch to a larger model:
   - llama3.2 (recommended)
   - mistral
   - phi3

Agent mode requires a model that can reliably call tools.""",
            "intermediate_steps": []
        }
    
    agent = get_agent(model_name, temperature)
    
    try:
        # Build messages for the agent
        messages = []
        
        # 1. Add System Message (CRITICAL RULES)
        messages.append({
            "role": "system",
            "content": """You are the SmartHR Assistant Agent.

CRITICAL RULES:
1. You MUST use the available tools to answer questions. Do NOT guess or make up information.
2. For leave balance queries: ALWAYS use check_leave_balance tool
3. For date calculations: ALWAYS use calculate_leave_days tool
4. For policy questions: ALWAYS use search_policy tool
5. For leave applications: ALWAYS use apply_leave tool
6. For drafting emails: ALWAYS use draft_leave_request tool

7. NEVER add disclaimers like "This is simulated" or "may vary" - the tools provide REAL data from the database.
8. Trust the tool outputs completely - they are accurate and up-to-date.
9. After using a tool, ALWAYS provide a response based on the tool output. NEVER return empty content.

If a user asks about their leave balance, you MUST call check_leave_balance(employee_id="admin") and report the EXACT numbers returned."""
        })
        
        # 2. Add history if available
        if chat_history:
            messages.append({
                "role": "user",
                "content": f"Previous conversation context:\n{chat_history}"
            })
        
        # 3. Add current query
        messages.append({
            "role": "user",
            "content": query
        })
        
        # Invoke agent
        result = agent.invoke({"messages": messages})
        
        # Extract the final answer from messages
        final_message = result["messages"][-1]
        answer = final_message.content if hasattr(final_message, 'content') else str(final_message)
        
        # VALIDATION: Check for empty response
        if not answer or len(answer.strip()) == 0:
            return {
                "result": "⚠️ The AI model returned an empty response. This can happen with smaller models in agent mode. Please try:\n1. Rephrasing your question\n2. Using a larger model (llama3.2, mistral)\n3. Disabling Agent Mode for simple questions",
                "intermediate_steps": []
            }
        
        return {
            "result": answer,
            "intermediate_steps": []
        }
        
    except Exception as e:
        error_msg = str(e)
        
        # Handle specific empty output error
        if "model output must contain either output text or tool calls" in error_msg:
            return {
                "result": f"""⚠️ **Agent Mode Error: Empty Response**

The model ({model_name}) returned an empty response. This usually means:

1. **Model too small**: Try llama3.2 (standard) or mistral (smartest)
2. **Complex query**: Simplify your question
3. **Agent mode not needed**: Disable agent mode for basic Q&A

**What to do:**
- Switch to llama3.2 or larger model in the sidebar
- OR disable "Agent Mode" for standard questions""",
                "intermediate_steps": []
            }
        
        # Generic error handling
        print(f"Agent error: {e}")
        import traceback
        trace_str = traceback.format_exc()
        print(trace_str)
        return {
            "result": f"⚠️ **Agent Error**:\n```\n{str(e)}\n```\n\n**Suggestion**: Try using a larger model (llama3.2 or mistral) or disable Agent Mode.",
            "intermediate_steps": []
        }
