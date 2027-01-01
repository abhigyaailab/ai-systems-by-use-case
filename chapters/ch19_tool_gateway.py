"""Chapter 19: checks a company tool server makes on every call.

This is the part behind an MCP server. Use an official MCP SDK for the protocol.
"""

TOOLS = {
    "read_ticket": {"scope": "tickets:read", "args": {"ticket_id": str}},
    "close_ticket": {"scope": "tickets:write", "args": {"ticket_id": str, "reason": str}},
}


def visible(scopes):
    return sorted(n for n, t in TOOLS.items() if t["scope"] in scopes)


def call(token, name, args, tickets, log, server="tickets-api"):
    """token = already verified {"user", "team", "scopes", "audience"}."""
    def done(result):
        log.append((token["user"], name, "error" in result))
        return result

    if token["audience"] != server:
        return done({"error": "token is for another server"})
    tool = TOOLS.get(name)
    if tool is None or tool["scope"] not in token["scopes"]:
        return done({"error": "unknown tool"})
    if set(args) != set(tool["args"]) or any(
            not isinstance(args[k], kind) for k, kind in tool["args"].items()):
        return done({"error": f"expected exactly {sorted(tool['args'])}"})
    ticket = tickets.get(args["ticket_id"])
    if ticket is None or ticket["team"] != token["team"]:
        return done({"error": "ticket not found"})
    if name == "close_ticket":
        ticket["open"] = False
    return done({"ticket": dict(ticket)})


if __name__ == "__main__":
    tickets = {"T1": {"team": "web", "open": True}, "T2": {"team": "pay", "open": True}}
    me = {"user": "ana", "team": "web", "scopes": {"tickets:read"}, "audience": "tickets-api"}
    log = []
    print(visible(me["scopes"]))
    print(call(me, "read_ticket", {"ticket_id": "T1"}, tickets, log))
    print(call(me, "read_ticket", {"ticket_id": "T2"}, tickets, log))
    print(call(me, "close_ticket", {"ticket_id": "T1", "reason": "done"}, tickets, log))
