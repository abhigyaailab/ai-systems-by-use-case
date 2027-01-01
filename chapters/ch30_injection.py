"""Chapter 30: limit what an agent can do after it reads untrusted text."""

READS_UNTRUSTED = {"read_email", "open_web_page"}
READS_PRIVATE = {"search_files", "read_contacts"}
SENDS_OUT = {"send_email", "post_web", "open_web_page"}  # a URL can carry data out


class Session:
    """Remember what this session has touched. The model cannot reset it."""
    def __init__(self):
        self.untrusted = self.private = False

    def check(self, tool, approved=False):
        if tool not in READS_UNTRUSTED | READS_PRIVATE | SENDS_OUT:
            return "deny"
        if tool in SENDS_OUT and self.untrusted and self.private and not approved:
            return "ask a person"
        self.untrusted |= tool in READS_UNTRUSTED
        self.private |= tool in READS_PRIVATE
        return "allow"


if __name__ == "__main__":
    s = Session()
    print([(t, s.check(t)) for t in ("read_email", "search_files", "send_email", "open_web_page")])
