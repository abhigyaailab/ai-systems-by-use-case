"""Chapter 15: a gate between a browser agent and the page."""
from urllib.parse import urlsplit

FINAL = {"pay", "buy", "submit", "delete", "send", "confirm"}


def gate(action, allowed_hosts, page_now):
    """action = {"kind", "label", "url", "page_seen"}. Returns allow, ask or stop."""
    url = urlsplit(action["url"])
    if url.scheme != "https" or url.hostname not in allowed_hosts:
        return "stop: site not allowed"
    if action["page_seen"] != page_now:
        return "stop: page changed, look again"
    if action["kind"] == "type" and action.get("secret"):
        return "stop: the person types secrets"
    # Labels help, but they can lie. Keep a server-side rule for real money too.
    if action["kind"] == "click" and FINAL & set(action["label"].lower().split()):
        return "ask: show the person the final details"
    return "allow"


if __name__ == "__main__":
    base = {"kind": "click", "label": "Next", "url": "https://visa.example/step2", "page_seen": "v1"}
    hosts = {"visa.example"}
    print(gate(base, hosts, "v1"))
    print(gate({**base, "label": "Submit application"}, hosts, "v1"))
    print(gate({**base, "url": "https://visa.example.evil.test/"}, hosts, "v1"))
    print(gate(base, hosts, "v2"))
