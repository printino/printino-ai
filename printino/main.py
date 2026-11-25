from printino.agent import build_graph

if __name__ == "__main__":
    app = build_graph()
    result = app.invoke({"message": ""})
    print(result["message"])
