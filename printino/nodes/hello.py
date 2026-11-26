from printino.state import OrderState


def hello_node(state: OrderState) -> dict:
    name = state["message"].split()[0]
    return {"message": f"hello {name}!!!"}
