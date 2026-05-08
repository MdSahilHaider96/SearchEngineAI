from rich.console import Console
from rich.panel import Panel
from agents import build_search_agent, build_reader_agent, get_writer_chain, get_critic_chain
import re

console = Console()

def run_research_pipeline(topic: str) -> dict:
    state = {"query": topic} 

    # STEP 1: Search Agent
    console.print("\n[bold cyan]Step 1 - Running Search Agent...[/bold cyan]")
    search_agent = build_search_agent()
    
    search_result = search_agent.invoke({
        "input": f"Search the web for recent and reliable information on the following topic: {topic}. Return Titles, URLs, and snippets."
    })
    state['search_result'] = search_result["output"]
    console.print(Panel(state['search_result'][:500] + "...", title="Search Agent Output (Truncated)", style="cyan"))

    # STEP 2: Reader Agent

    console.print("\n[bold blue]Step 2 - Running Reader Agent...[/bold blue]")
    reader_agent = build_reader_agent()

    url_match = re.search(r"URL:\s*(https?://[^\s]+)", state['search_result'])
    reader_input = url_match.group(1) if url_match else state['search_result']

    reader_result = reader_agent.invoke({
        "input": reader_input
    })
    state['scraped_content'] = reader_result["output"]
    console.print(Panel(state['scraped_content'][:500] + "...", title="Reader Agent Output (Truncated)", style="blue"))

    # STEP 3: Writer Chain
    console.print("\n[bold magenta]Step 3 - Running Writer Chain...[/bold magenta]")
    
    research_combined = f"""
        Search Results: {state.get('search_result', '')}
        Detailed Scraped Content: {state.get('scraped_content', '')} 
    """
    
    writer_chain = get_writer_chain()
    state['report'] = writer_chain.invoke({
        "query": topic, 
        "topic": topic,
        "research": research_combined
    })
    console.print(Panel(state['report'], title="Writer Chain Output", style="magenta"))

    # STEP 4: Critic Chain
    
    console.print("\n[bold green]Step 4 - Running Critic Chain...[/bold green]")
    
    critic_chain = get_critic_chain()
    state['feedback'] = critic_chain.invoke({
        "query": topic,
        "report": state['report'],
    })
    console.print(Panel(state['feedback'], title="Critic Feedback", style="green"))

    return state

if __name__ == "__main__":
    console.print("[bold yellow]Multi-Agent Research System Initialized[/bold yellow]")
    user_topic = input("Enter the topic for research: ")
    final_state = run_research_pipeline(user_topic)
    console.print("\n[bold green]Pipeline Execution Complete![/bold green]")