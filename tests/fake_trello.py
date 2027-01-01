#!/usr/bin/env python3
"""A stand-in for Trello's connector, for testing the skill without touching a real account.

It takes the same tool names, actions and arguments as Trello's own connector (schemas read on
December 31, 2026), refuses what the real one refuses, and keeps the boards in a JSON file.

Usage: fake_trello.py STATE.json TOOL '{"action": "...", ...}'
       fake_trello.py STATE.json --new [--timezone Europe/London] [--fail-once TOOL.ACTION]
       fake_trello.py STATE.json --show
"""
import json
import re
import sys
from pathlib import Path

WS = "ari:cloud:trello::workspace/"
COLORS = {c + s for c in ("green", "yellow", "orange", "red", "purple", "blue", "sky", "lime", "pink", "black")
          for s in ("", "_dark", "_light")}
REMINDERS = {-1, 0, 5, 10, 15, 60, 120, 1440, 2880, 10080, 20160}
# action: (required, optional)
TOOLS = {
    "trelloReadMember": {"get_me": ((), ())},
    "trelloReadWorkspace": {"list": ((), ("limit", "cursor")), "get": (("workspaceId",), ())},
    "trelloSearch": {"search_boards": (("query",), ("limit", "partial", "workspaceIds", "cursor")),
                     "search_cards": (("query",), ("limit", "partial", "workspaceIds", "boardIds", "cursor"))},
    "trelloReadBoard": {"list": ((), ("filter", "limit", "visibility", "cursor")),
                        "list_by_workspace": (("workspaceId",), ("filter", "limit", "visibility", "cursor")),
                        "get": (("boardId",), ()), "list_labels": (("boardId",), ("limit", "cursor"))},
    "trelloReadList": {"list_by_board": (("boardId",), ("limit", "cursor")), "get": (("listId",), ())},
    "trelloReadCard": {"get": (("cardIdOrUrl",), ()),
                       "list_by_board": (("boardIdOrUrl",), ("filter", "limit", "cursor")),
                       "list_by_list": (("listId",), ("filter", "limit", "cursor")),
                       "list_comments": (("cardIdOrUrl",), ("limit", "cursor"))},
    "trelloReadChecklist": {"list_by_card": (("cardId",), ("limit", "cursor")), "get": (("checklistId",), ())},
    "trelloWriteBoard": {"create": (("workspaceId", "name"), ("visibility", "desc", "prefs")),
                         "update": (("boardId",), ("name", "desc", "visibility")),
                         "create_label": (("boardId", "name", "color"), ()),
                         "update_label": (("labelId",), ("name", "color")), "archive": (("boardId",), ())},
    "trelloWriteList": {"create": (("boardId", "name"), ("pos",)), "update": (("listId", "name"), ()),
                        "archive": (("listId",), ()), "move": (("listId", "pos"), ("boardId",))},
    "trelloWriteCard": {"create": (("listId", "name"), ("desc", "due", "dueReminder", "pos")),
                        "update": (("cardId",), ("name", "desc", "due", "dueReminder")),
                        "move": (("cardId", "listId"), ("boardId", "pos")), "archive": (("cardId",), ()),
                        "mark_done": (("cardId",), ()), "attach_label": (("cardId", "labelId"), ()),
                        "detach_label": (("cardId", "labelId"), ()), "add_comment": (("cardId", "text"), ()),
                        "update_comment": (("cardId", "commentId", "text"), ())},
    "trelloWriteChecklist": {"create": (("cardId", "name"), ("pos",)),
                             "add_item": (("checklistId", "text"), ("pos", "due", "memberId")),
                             "update_item": (("checklistId", "itemId"), ("text", "checked", "pos", "toChecklistId", "due")),
                             "update": (("checklistId",), ("name", "pos")),
                             "add_member": (("checklistId", "itemId", "memberId"), ())},
}


class Refused(Exception):
    pass


def new_state(timezone="Europe/London", fail_once=None, workspaces=("Trello Workspace",)):
    state = {"next": 1, "timezone": timezone, "fail_once": fail_once, "calls": [], "workspaces": [],
             "boards": [], "labels": [], "lists": [], "cards": [], "checklists": [], "items": [], "comments": []}
    for name in workspaces:
        state["workspaces"].append({"id": WS + new_id(state), "name": name})
    return state


def new_id(state):
    state["next"] += 1
    return format(state["next"], "024x")


def ari(kind, state):
    return f"ari:cloud:trello::{kind}/workspace/w1/{new_id(state)}"


def find(state, kind, value):
    for row in state[kind]:
        if value in (row["id"], row.get("url")):
            return row
    raise Refused(f"{kind[:-1]} not found: {value}")


def place(rows, pos):
    used = [r["position"] for r in rows] or [0]
    return min(used) / 2 if pos == "top" else max(used) + 16384 if pos in (None, "bottom") else pos


def ordered(rows):
    return sorted(rows, key=lambda r: r["position"])


def call(state, tool, args):
    if tool not in TOOLS:
        raise Refused(f"unknown tool {tool}")
    action = args.get("action")
    if action not in TOOLS[tool]:
        raise Refused(f"unknown action {action!r} for {tool}; use one of {sorted(TOOLS[tool])}")
    need, may = TOOLS[tool][action]
    given = set(args) - {"action"}
    if set(need) - given:
        raise Refused(f"{action} needs {sorted(set(need) - given)}")
    if given - set(need) - set(may):
        raise Refused(f"{action} does not take {sorted(given - set(need) - set(may))}")
    for key, value in args.items():
        if key.endswith("Id") and not str(value).startswith("ari:") and not (tool == "trelloReadBoard" and action == "get"):
            raise Refused(f"{key} must be a Trello ARI, not a link or short id")
    if "due" in args:
        if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z", str(args["due"])):
            raise Refused("due must be a UTC ISO 8601 date-time such as 2026-06-01T17:00:00.000Z")
        if tool == "trelloWriteChecklist":
            raise Refused("Checklist item due dates need a Standard, Premium or Enterprise workspace")
    if "memberId" in args:
        raise Refused("Assigning checklist items needs a Standard, Premium or Enterprise workspace")
    if "dueReminder" in args and (args["dueReminder"] not in REMINDERS or (action == "create" and "due" not in args)):
        raise Refused("dueReminder must be one of the listed values and needs due")
    if "color" in args and args["color"] not in COLORS:
        raise Refused(f"unknown color {args['color']}")
    result = run(state, tool, action, args)
    if state["fail_once"] == f"{tool}.{action}":  # the work was done, but the answer got lost
        state["fail_once"] = None
        raise Refused("504 upstream timeout; the request may or may not have been processed")
    return result


def run(state, tool, action, a):
    s = state
    if tool == "trelloReadMember":
        return {"id": "ari:cloud:trello::user/u1", "fullName": "Test Person", "prefs": {"timezone": s["timezone"]}}
    if tool == "trelloReadWorkspace":
        return {"workspaces": s["workspaces"], "hasNextPage": False}
    if tool == "trelloSearch":
        kind = "boards" if action == "search_boards" else "cards"
        return {"results": [r for r in s[kind] if a["query"].lower() in r["name"].lower() and not r["closed"]]}
    if tool == "trelloReadBoard":
        if action in ("list", "list_by_workspace"):
            return {"boards": [b for b in s["boards"] if not b["closed"] or a.get("filter") in ("all", "closed")]}
        board = find(s, "boards", a["boardId"])
        if action == "list_labels":
            return {"labels": [x for x in s["labels"] if x["board"] == board["id"]], "hasMore": False}
        return dict(board, lists=open_lists(s, board))
    if tool == "trelloReadList":
        if action == "get":
            row = find(s, "lists", a["listId"])
            return dict(row, cards=[{"id": c["id"], "name": c["name"]} for c in cards_in(s, row)])
        return {"lists": open_lists(s, find(s, "boards", a["boardId"]))}
    if tool == "trelloReadCard":
        if action == "get":
            return full_card(s, find(s, "cards", a["cardIdOrUrl"]))
        if action == "list_comments":
            card = find(s, "cards", a["cardIdOrUrl"])
            return {"comments": [c for c in s["comments"] if c["card"] == card["id"]]}
        if action == "list_by_list":
            return {"cards": [dict(c, checklists=[]) for c in cards_in(s, find(s, "lists", a["listId"]))]}
        board = find(s, "boards", a["boardIdOrUrl"])
        return {"lists": [dict(x, cards=[dict(c, checklists=[]) for c in cards_in(s, x)]) for x in open_lists(s, board)]}
    if tool == "trelloReadChecklist":
        if action == "get":
            return full_checklist(s, find(s, "checklists", a["checklistId"]))
        return {"checklists": full_card(s, find(s, "cards", a["cardId"]))["checklists"]}
    if tool == "trelloWriteBoard":
        return write_board(s, action, a)
    if tool == "trelloWriteList":
        return write_list(s, action, a)
    if tool == "trelloWriteCard":
        return write_card(s, action, a)
    return write_checklist(s, action, a)


def open_lists(s, board):
    return ordered(x for x in s["lists"] if x["board"] == board["id"] and not x["closed"])


def cards_in(s, row):
    return ordered(c for c in s["cards"] if c["list"] == row["id"] and not c["closed"])


def full_checklist(s, row):
    return dict(row, checkItems=ordered(i for i in s["items"] if i["checklist"] == row["id"]))


def full_card(s, card):
    return dict(card, checklists=[full_checklist(s, x) for x in ordered(c for c in s["checklists"] if c["card"] == card["id"])],
                labels=[x for x in s["labels"] if x["id"] in card["labels"]],
                comments=[c for c in s["comments"] if c["card"] == card["id"]])


def write_board(s, action, a):
    if action == "create":
        find(s, "workspaces", a["workspaceId"])
        if sum(not b["closed"] for b in s["boards"]) >= 10:
            raise Refused("Free workspaces can have 10 open boards")
        board = {"id": ari("board", s), "name": a["name"], "desc": a.get("desc", ""), "closed": False,
                 "visibility": a.get("visibility", "PRIVATE"), "workspace": a["workspaceId"]}
        board["url"] = f"https://trello.example/b/{board['id'][-6:]}"
        s["boards"].append(board)
        for i, name in enumerate(("To Do", "Doing", "Done"), 1):  # a new board may come with these
            s["lists"].append({"id": ari("list", s), "board": board["id"], "name": name, "position": i * 16384, "closed": False})
        for color in ("green", "yellow", "orange", "red", "purple", "blue"):
            s["labels"].append({"id": ari("label", s), "board": board["id"], "name": "", "color": color})
        return board
    if action == "create_label":
        row = {"id": ari("label", s), "board": find(s, "boards", a["boardId"])["id"], "name": a["name"], "color": a["color"]}
        s["labels"].append(row)
        return row
    if action == "update_label":
        row = find(s, "labels", a["labelId"])
        row.update({k: a[k] for k in ("name", "color") if k in a})
        return row
    row = find(s, "boards", a["boardId"])
    row.update({"closed": True} if action == "archive" else {k: a[k] for k in ("name", "desc", "visibility") if k in a})
    return row


def write_list(s, action, a):
    if action == "create":
        board = find(s, "boards", a["boardId"])
        row = {"id": ari("list", s), "board": board["id"], "name": a["name"],
               "position": place(open_lists(s, board), a.get("pos")), "closed": False}
        s["lists"].append(row)
        return row
    row = find(s, "lists", a["listId"])
    if action == "update":
        row["name"] = a["name"]
    elif action == "archive":
        row["closed"] = True
    else:
        row["position"] = place([x for x in s["lists"] if x["board"] == row["board"] and x is not row], a["pos"])
    return row


def write_card(s, action, a):
    if action == "create":
        row = find(s, "lists", a["listId"])
        card = {"id": ari("card", s), "list": row["id"], "name": a["name"], "desc": a.get("desc", ""), "due": a.get("due"),
                "dueReminder": a.get("dueReminder"), "complete": False, "closed": False, "labels": [],
                "position": place(cards_in(s, row), a.get("pos"))}
        card["url"] = f"https://trello.example/c/{card['id'][-6:]}"
        s["cards"].append(card)
        return card
    card = find(s, "cards", a["cardId"])
    if action == "update":
        card.update({k: a[k] for k in ("name", "desc", "due", "dueReminder") if k in a})
    elif action == "move":
        row = find(s, "lists", a["listId"])
        card["position"], card["list"] = place(cards_in(s, row), a.get("pos")), row["id"]
    elif action == "archive":
        card["closed"] = True
    elif action == "mark_done":
        card["complete"] = True
    elif action == "attach_label":
        label = find(s, "labels", a["labelId"])["id"]
        card["labels"] = sorted(set(card["labels"]) | {label})
    elif action == "detach_label":
        card["labels"] = [x for x in card["labels"] if x != a["labelId"]]
    elif action == "add_comment":
        row = {"id": f"ari:cloud:trello::action/{new_id(s)}", "card": card["id"], "text": a["text"]}
        s["comments"].append(row)
        return row
    else:
        row = find(s, "comments", a["commentId"])
        row["text"] = a["text"]
        return row
    return full_card(s, card)


def write_checklist(s, action, a):
    if action == "create":
        card = find(s, "cards", a["cardId"])
        rows = [x for x in s["checklists"] if x["card"] == card["id"]]
        row = {"id": ari("checklist", s), "card": card["id"], "name": a["name"], "position": place(rows, a.get("pos"))}
        s["checklists"].append(row)
        return dict(row, checkItems=[])
    row = find(s, "checklists", a["checklistId"])
    if action == "update":
        row["name"] = a.get("name", row["name"])
        if "pos" in a:
            row["position"] = place([x for x in s["checklists"] if x["card"] == row["card"] and x is not row], a["pos"])
        return full_checklist(s, row)
    if action == "add_item":
        rows = [i for i in s["items"] if i["checklist"] == row["id"]]
        item = {"id": ari("check-item", s), "checklist": row["id"], "name": a["text"], "state": "INCOMPLETE",
                "position": place(rows, a.get("pos"))}
        s["items"].append(item)
        return item
    item = find(s, "items", a["itemId"])
    if item["checklist"] != row["id"]:
        raise Refused("this item is not on that checklist")
    if "text" in a:
        item["name"] = a["text"]
    if "checked" in a:
        item["state"] = "COMPLETE" if a["checked"] else "INCOMPLETE"
    if "toChecklistId" in a:
        target = find(s, "checklists", a["toChecklistId"])
        if target["card"] != row["card"]:
            raise Refused("items can only move between checklists on the same card")
        item["checklist"] = target["id"]
    if "pos" in a:
        item["position"] = place([i for i in s["items"] if i["checklist"] == item["checklist"] and i is not item], a["pos"])
    return item


def show(s):
    """The boards as plain text, for a person to read."""
    out = []
    for board in s["boards"]:
        out.append(f"BOARD {board['name']} ({board['visibility']}{', closed' if board['closed'] else ''})\n  {board['desc']}")
        for row in open_lists(s, board):
            out.append(f"\n== {row['name']}")
            for card in cards_in(s, row):
                card = full_card(s, card)
                labels = ", ".join(x["name"] or x["color"] for x in card["labels"])
                extra = "; ".join(x for x in (labels, card["due"] and f"due {card['due']}", card["complete"] and "done") if x)
                out.append(f"  * {card['name']}" + (f"  [{extra}]" if extra else ""))
                out += [f"      | {line}" for line in card["desc"].splitlines() if line]
                for x in card["checklists"]:
                    out.append(f"      {x['name']}:")
                    out += [f"        [{'x' if i['state'] == 'COMPLETE' else ' '}] {i['name']}" for i in x["checkItems"]]
                out += [f"      comment: {c['text']}" for c in card["comments"]]
    return "\n".join(out)


def main(argv):
    path = Path(argv[1])
    if argv[2] == "--new":
        opts = dict(zip(argv[3::2], argv[4::2]))
        spaces = opts.get("--workspaces", "Trello Workspace").split(",")
        path.write_text(json.dumps(new_state(opts.get("--timezone", "Europe/London"), opts.get("--fail-once"), spaces)))
        return 0
    state = json.loads(path.read_text())
    if argv[2] == "--show":
        print(show(state))
        return 0
    args = json.loads(argv[3])
    try:
        answer, ok = call(state, argv[2], args), True
    except Refused as error:
        answer, ok = {"error": str(error)}, False
    state["calls"].append({"tool": argv[2], "args": args, "ok": ok, **({} if ok else {"error": answer["error"]})})
    path.write_text(json.dumps(state))
    print(json.dumps(answer, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
