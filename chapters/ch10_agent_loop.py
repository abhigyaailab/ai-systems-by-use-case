"""Chapter 10: the loop inside every agent, with limits."""
import json


def run(goal, model, tools, max_steps=6, max_tokens=20_000):
    """model(history) returns {"tool", "args", "tokens"} or {"answer", "tokens"}."""
    history, seen, used = [("goal", goal)], {}, 0
    for step in range(1, max_steps + 1):
        move = model(history)
        used += move["tokens"]
        if used > max_tokens:
            return {"stopped": "token limit", "steps": step}
        if "answer" in move:
            return {"answer": move["answer"], "steps": step}
        tool = tools.get(move["tool"])
        call = json.dumps([move["tool"], move["args"]], sort_keys=True)
        if tool is None:
            result = {"error": f"no such tool, choose from {sorted(tools)}"}
        else:
            try:
                result = tool(**move["args"])
            except Exception as error:  # the model sees the error and may correct itself
                result = {"error": f"{type(error).__name__}: {error}"}
        seen.setdefault(call, []).append(json.dumps(result, sort_keys=True, default=str))
        if seen[call][-3:] == [seen[call][-1]] * 3:
            return {"stopped": "same call, same result, three times", "steps": step}
        history.append((move["tool"], result))
    return {"stopped": "step limit", "steps": max_steps}


if __name__ == "__main__":
    def good(history):
        if len(history) == 1:
            return {"tool": "stock", "args": {"item": "lamp"}, "tokens": 500}
        return {"answer": f"We have {history[-1][1]} lamps.", "tokens": 600}

    def stuck(history):
        return {"tool": "stock", "args": {"item": "lmap"}, "tokens": 500}

    tools = {"stock": lambda item: {"lamp": 4}[item]}
    print(run("How many lamps?", good, tools))
    print(run("How many lamps?", stuck, tools))
