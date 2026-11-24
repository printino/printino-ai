from langgraph.graph import StateGraph, START, END
from printino.state import OrderState
from printino.nodes.hello import hello_node

def build_graph(checkpointer=None):
    g = StateGraph(OrderState)
    g.add_node("hello", hello_node)
    g.add_edge(START, "hello")
    g.add_edge("hello", END)
    return g.compile(checkpointer=checkpointer)

graph = build_graph()