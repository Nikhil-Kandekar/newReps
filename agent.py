from langchain.tools import tool
import os, getpass
from playwright.sync_api import sync_playwright, Page, expect

@tool
def github_login(username: str, password: str):
    """
    Logs into GitHub.
    
    Parameters:
    - username: Your GitHub username
    - password: Your GitHub password
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        page.goto("https://github.com/login")

        page.fill('xpath=//*[@id="login_field"]', username)
        page.fill('xpath=//*[@id="password"]', password)
        page.click('xpath=/html/body/div[1]/div[3]/main/div/div[2]/form/div[3]/input')
        page.wait_for_url("https://github.com/", timeout=10000)
        expect(page).to_have_url("https://github.com/")

        # browser.close()
        
    return f"✅ Logged into GitHub successfully as {username}!"

@tool
def create_repo(repo_name: str, description: str = "", private: bool = False, 
                initialize_with_readme: bool = True, ignore_file: bool = False, 
                add_license: str = None):
    """
    Creates a new GitHub repository.
    
    Parameters:
    - repo_name: The name of the repository to create
    - description: A short description of the repository
    - private: Boolean indicating if the repository should be private
    - initialize_with_readme: Boolean indicating if the repository should be initialized with a README file
    - ignore_file: Boolean indicating if a .gitignore file should be added
    - add_license: type of license to add to the repository
    """
    """
    Logs into GitHub and creates a new repository with failsafe for slow page load.
    """
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            screen={"width": 1920, "height": 1080}
        )
        page = context.new_page()

        page.goto("https://github.com/login")
        page.fill('xpath=//*[@id="login_field"]', username)
        page.fill('xpath=//*[@id="password"]', password)
        page.click('xpath=/html/body/div[1]/div[3]/main/div/div[2]/form/div[3]/input')
        page.wait_for_url("https://github.com/", timeout=10000)

        page.goto("https://github.com/new")
        page.fill('xpath=//*[@id="repository-name-input"]', repo_name)

        try:
            page.wait_for_selector('#RepoNameInput-is-available')
            # submit_btn = page.locator('button[type="submit"]')
            # submit_btn.scroll_into_view_if_needed()  # optional
            # submit_btn.click()
            
            page.click('xpath=/html/body/div[1]/div[6]/main/react-app/div/form/div[4]/button') 
            
        except TimeoutError:
            return f" Failed to create repository '{repo_name}': button did not appear in time."

        # Wait for repo page to load
        page.wait_for_selector('xpath=//*[@id="repo-title-component"]/strong')
        if repo_name in page.url:
            browser.close()
            return f" Repository '{repo_name}' created successfully on GitHub!"
        else:
            browser.close()
            return f"Failed to create repository '{repo_name}': unexpected URL {page.url}"
        

    return f" Failed to create repository!"


import getpass
import os
os.environ["USER_AGENT"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
from dotenv import load_dotenv
load_dotenv()


from typing import Annotated

from typing_extensions import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages


class State(TypedDict):
    # Messages have the type "list". The `add_messages` function
    # in the annotation defines how this state key should be updated
    # (in this case, it appends messages to the list, rather than overwriting them)
    messages: Annotated[list, add_messages]


graph_builder = StateGraph(State)

if not os.environ.get("MISTRAL_API_KEY"):
  os.environ["MISTRAL_API_KEY"] = getpass.getpass("Enter API key for Mistral AI: ")

from langchain.chat_models import init_chat_model

llm = init_chat_model("mistral-large-latest", model_provider="mistralai")

llm_with_tools = llm.bind_tools([github_login])


def chatbot(state: State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

graph_builder.add_node("chatbot", chatbot)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)
graph = graph_builder.compile()


def stream_graph_updates(user_input: str):
    for event in graph.stream({"messages": [{"role": "user", "content": user_input}]}):
        for value in event.values():
            print("Assistant:", value["messages"][-1].content)

def should_create_repo(user_input: str) -> bool:
    """
    Use LLM to detect if the user wants to create a GitHub repository.
    Returns True if intent matches, False otherwise.
    """
    prompt = f"""
    You are an intent analyzer. 
    Decide if the user wants to create a GitHub repository. 
    Respond only with 'yes' or 'no'.

    User input: "{user_input}"
    """
    response = llm.invoke([{"role": "user", "content": prompt}])
    text = response.lower() if isinstance(response, str) else str(response)
    return "yes" in text

while True:
    try:
        user_input = input("User: ")
        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
            break
        if should_create_repo(user_input):
            # if "create a github repo" in user_input.lower():
            # username = input("Enter GitHub username: ") 
            username = "nikhilbkandekar@gmail.com"
            # password = getpass.getpass("Enter GitHub password: ")
            password = "Nbk@123Nbk"
            repoName = input("Enter Repository Name: ")
            # tool_output = github_login.invoke({"username": username, "password": password})
            tool_output2 = create_repo.invoke({"repo_name": repoName})
            print("Assistant:", tool_output2)
        else:
            stream_graph_updates(user_input)
    except:
        # user_input = "What do you know about LangGraph?"
        print("User: " + user_input)
        # stream_graph_updates(user_input)
        break