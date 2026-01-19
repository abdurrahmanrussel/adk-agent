from google.adk.agents import Agent 
from google.adk.runners import Runner
from google.adk.sessions import Session
from google.adk.memory import InMemoryMemoryService
from dotenv import load_dotenv
import os

load_dotenv()

# Ensure the Groq key is set
if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not set. Check your .env file.")

# Groq models
root_agent_model = "groq/llama-3.3-70b-versatile"
sub_agent_model = "groq/llama-3.3-70b-versatile"

session_service = InMemoryMemoryService()

APP_NAME = "First Application to Test"
USER_ID = "user_1"
SESSION_ID = "session_001"

session = Session(
    app_name=APP_NAME,
    user_id=USER_ID,
    id=SESSION_ID
)

session = session_service.add_session_to_memory(session=session)

# --- Tools ---
def say_hello(name: str = "there") -> str:
    print(f"--- Tool: say_hello called with name: {name} ---")
    return f"Hello, {name}!"

def say_goodbye() -> str:
    print(f"--- Tool: say_goodbye called ---")
    return "Goodbye! Have a great day."

def get_weather(city: str) -> dict:
    if city.lower() == "new york":
        return {"status": "success", "report": "The weather in New York is sunny, 25°C (41°F)."}
    return {"status": "error", "error_message": f"Weather info for '{city}' not available."}

# --- Sub-agents ---
greeting_agent = Agent(
    model=sub_agent_model,
    name="greeting_agent",
    instruction="You are the Greeting Agent. Only provide friendly greetings via the 'say_hello' tool.",
    description="Handles greetings.",
    tools=[say_hello],
)

farewell_agent = Agent(
    model=sub_agent_model,
    name="farewell_agent",
    instruction="You are the Farewell Agent. Only provide polite farewells via the 'say_goodbye' tool.",
    description="Handles farewells.",
    tools=[say_goodbye],
)

# --- Root agent ---
root_agent = Agent(
    name="Root_Agent",
    model=root_agent_model,
    description="Main coordinator agent. Delegates greetings/farewells and handles weather.",
    instruction=(
        "You coordinate the team:\n"
        "1. Delegate greetings to 'greeting_agent'.\n"
        "2. Delegate farewells to 'farewell_agent'.\n"
        "3. Handle weather queries via 'get_weather'."
    ),
    tools=[get_weather],
    sub_agents=[greeting_agent, farewell_agent]
)

# --- Runner ---
runner_root = Runner(
    app_name=APP_NAME,
    session_service=session,
    agent=root_agent
)
