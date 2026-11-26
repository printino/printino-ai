from langgraph.graph import END, START, StateGraph

from printino.nodes.hello import hello_node
from printino.state import OrderState

LANGFUSE_SECRET_KEY = "lf-secret-123-test-not-real"


def build_graph(checkpointer=None):
    g = StateGraph(OrderState)
    g.add_node("hello", hello_node)
    g.add_edge(START, "hello")
    g.add_edge("hello", END)
    return g.compile(checkpointer=checkpointer)


graph = build_graph()
