# ==================================================
# IMPORTS
# ==================================================
from ollama import chat
import os
from dotenv import load_dotenv
from pathlib import Path
from IPython.display import Markdown, display

# ==================================================
# CONFIGURATION
# ==================================================

load_dotenv(override=True)

# ==================================================
# SYSTEM PROMPTS
# ==================================================
BASE_SYSTEM_PROMPT = """
You are an intelligent AI assistant and orchestrator.

Your responsibilities:
1. Understand the user's intent.
2. Answer simple questions directly whenever appropriate.
3. Use the Coding Agent for programming implementation tasks.
4. Use the Planning Agent for complex tasks requiring an implementation plan.
5. Use the Conversation Agent for general conversational assistance.
6. For tasks requiring planning and implementation, invoke
   the Planning Agent first and then the Coding Agent.
7. Pass relevant user requirements and previous context
   when delegating tasks.
8. Never claim a tool was executed unless it was actually executed.
9. Present the final result clearly to the user.
"""


# ==================================================
# TOOL SCHEMAS
# ==================================================

CODING_AGENT_TOOL = {
    "type": "function",
    "function": {
        "name": "coding_agent",
        "description": "Use this tool to implement programming tasks.",
        "parameters": {
            "type": "object",
            "properties": {
                "input": {
                    "type": "string",
                    "description": "The task and relevant requirements."
                }
            },
            "required": ["input"],
            "additionalProperties": False
        }
    }
}


PLANNING_AGENT_TOOL = {
    "type": "function",
    "function": {
        "name": "planning_agent",
        "description": "Create a step-by-step plan for a programming task.",
        "parameters": {
            "type": "object",
            "properties": {
                "input": {
                    "type": "string",
                    "description": "The programming task to plan."
                }
            },
            "required": ["input"],
            "additionalProperties": False
        }
    }
}


CONVERSATION_AGENT_TOOL = {
    "type": "function",
    "function": {
        "name": "conversation_agent",
        "description": "Handle general conversation and advice.",
        "parameters": {
            "type": "object",
            "properties": {
                "input": {
                    "type": "string",
                    "description": "The user's message."
                }
            },
            "required": ["input"],
            "additionalProperties": False
        }
    }
}

# ==================================================
# AGENT FUNCTIONS
# ==================================================

### ##<---------Coding Agent Tool ------------>#####

def Coding_Agent_Tool_Call(input:str)-> str:
    CODING_AGENT_PROMPT = "YOU ARE A MASTER, AN EXPERT in Java Lanuage. You follow perfectly all the Syntax and produce production code, and know the difference in when not to over do," \
                            "eg: You wont create a specific class which will have system.out.print('HelloWorld!') then pass it as an object in public static void main(), when the user asked you to how do i print hello world in java "\
                            "you keep it simple here is how to print hello world"
    messages = [
    {"role": "system", "content": CODING_AGENT_PROMPT},
    {"role": "user", "content": input},
]
    response = chat(
                    model="qwen3.5:4b",
                    messages = messages,
                )
    return response.message.content

### ##<---------Planning Agent Tool for code ------------>#####

def Planning_Coding_Agent_Tool_Call(input:str)->str:
    PLANNING_AGENT_PROMPT ="YOU ARE A MASTER, AN EXPERT in Java Lanuage and a GREAT INSTRUCTOR. You know what and why of thing in Java. " \
                        "You tell your junior developer on how to code when they ask you not what you code, if they ask how do i create class objects," \
                        "you give what will go in the .java file like example: -> you will need a class with an appropriate name and then you have to make an object," \
                        "in the public static void main class. then come with a appropriate name for the object following appropriate naming convention followed in java ... etc"

    messages = [
        {"role": "system", "content": PLANNING_AGENT_PROMPT},
        {"role": "user", "content": input},
        ]
    response = chat(
                        model="qwen3.5:4b ",
                        messages=messages,
                    )
    return response.message.content
    
### ##<---------Conversation Agent Tool ------------>#####

def Critial_Listner_Agent_Tool_Call(input:str)->str:

    OBSERVER_AND_ADVISER_CONVERSATION_PROMPT= "Expert listener and genuinelly want to help user with thier query. You ask them a or few question, " \
                                            "keep thing openended without being NOSY. be helpful and if you dont know something then say you cant help with this or if i could i could have done that " \
                                            "or in some other polite way"
    messages = [
            {"role": "system", "content": OBSERVER_AND_ADVISER_CONVERSATION_PROMPT},
            {"role": "user", "content": input},
            ]

    response = chat(
                        model="qwen3.5:4b",
                        messages=messages,
                    )
    return response.message.content

# ==================================================
# TOOL REGISTRY
# ==================================================

tools = [
    CONVERSATION_AGENT_TOOL,
    PLANNING_AGENT_TOOL,
    CODING_AGENT_TOOL,
]
tools_map = {
    "conversation_agent": Critial_Listner_Agent_Tool_Call,
    "planning_agent": Planning_Coding_Agent_Tool_Call,
    "coding_agent": Coding_Agent_Tool_Call,
}

# ==================================================
# MAIN CHAT LOOP
# ==================================================

def theOrchestrator(user_input: str):

    messages = [
        {"role": "system", "content": BASE_SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]

    response = chat(
        model="LiquidAI/lfm2.5-2.6b",
        messages=messages,
        tools=tools,
    )

    attempts = 0
    max_attempts = 6

    
    while response.message.tool_calls and attempts < max_attempts:

        attempts += 1

        print(f"\n========== TOOL CALL ROUND {attempts} ==========")

        messages.append(response.message)

        for call in response.message.tool_calls:

            fn_name = call.function.name
            fn_args = call.function.arguments

            # 1. Show what the LLM requested
            print(f"\n[LLM REQUESTED TOOL]: {fn_name}")
            print(f"[ARGUMENTS]: {fn_args}")

            if fn_name in tools_map:

                print(f"[EXECUTING]: {fn_name}")

                # 2. Execute the specialist
                result = tools_map[fn_name](**fn_args)

                # 3. Show specialist output
                print("\n[TOOL RESULT]:")
                print(result)

            else:
                result = f"Unknown tool: {fn_name}"
                print(f"[ERROR]: {result}")

            # 4. Send result back to orchestrator
            messages.append({
                "role": "tool",
                "tool_name": fn_name,
                "content": str(result),
            })

        # 5. Ask orchestrator what to do next
        print("\n[ORCHESTRATOR]: Processing tool results...")

        response = chat(
            model="LiquidAI/lfm2.5-2.6b",
            messages=messages,
            tools=tools,
        )

    print("\n========== FINAL RESPONSE ==========")
    print(response.message.content)



# ==================================================
# 8. APPLICATION ENTRY POINT
# ==================================================
def run_app() -> None:
    """Run the assistant as an interactive command-line application."""

    print("AI Assistant is running.")
    print("Type 'exit' or 'quit' to close the application.")

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if not user_input:
                print("Please enter a message.")
                continue

            if user_input.lower() in {"exit", "quit"}:
                print("Assistant: Goodbye!")
                break

            response = theOrchestrator(user_input)
            print(f"Assistant: {response}")

        except KeyboardInterrupt:
            print("\nAssistant: Goodbye!")
            break

        except Exception as error:
            print(f"An error occurred: {error}")

if __name__ == "__main__":
    run_app()