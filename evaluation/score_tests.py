"""Open a page for scoring the saved replies by hand.

Run it from the project folder:  python -m evaluation.score_tests
Every score is saved at once in evaluation/results/run1/scores.csv.
"""

import argparse
import random
import threading
import webbrowser

import uvicorn
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route

from evaluation import results_store as store
from src import config

HOST, PORT = "127.0.0.1", 8001     # the chatbot itself uses port 8000
run = "run1"
rows = []


def in_scoring_order(found):
    """Mix "on" and "off" in each pair, so the scorer cannot tell them apart."""
    order = {}
    for name in sorted({row["id"] for row in found}):
        pair = [row for row in found if row["id"] == name]
        random.Random(name).shuffle(pair)
        order[name] = pair
    return [row for pair in order.values() for row in pair]


def page_data(row):
    """What the scorer sees. It leaves out the setup, concern and trace."""
    pair = [other for other in rows if other["id"] == row["id"]]
    shown = ("id", "area", "history", "question", "expected", "behaviour",
             "reply", "english", "referrals", "cited", "passages")
    return {**{name: row[name] for name in shown},
            "version": "AB"[pair.index(row)] if len(pair) > 1 else "",
            "needs_document": store.needs_document(row),
            "has_claims": store.has_claims(row),
            "suggested": store.same_behaviour(row),
            "score": store.read_scores(run).get((row["id"], row["setup"]))}


async def page(request):
    return FileResponse(config.EVALUATION_DIR / "score_page.html")


async def font(request):
    return FileResponse(config.ROOT / "web" / "nunito.woff2")


async def get_rows(request):
    return JSONResponse({"run": run, "rows": [page_data(row) for row in rows]})


async def save_score(request):
    """Check one score, and save it."""
    data = await request.json()
    row = rows[int(data["index"])]
    passages = {str(passage["number"]) for passage in row["passages"]}
    relevant = [str(number) for number in data["relevant"]]
    allowed = (data["behaviour"] in (0, 1) and data["correctness"] in (0, 1, 2)
               and data["faithfulness"] in ((0, 1, 2) if store.has_claims(row)
                                            else (None,))
               and set(relevant) <= passages)
    if not allowed:
        return JSONResponse({"error": "Wrong score"}, status_code=400)
    scores = store.read_scores(run)
    scores[row["id"], row["setup"]] = {
        "id": row["id"], "setup": row["setup"],
        "behaviour": data["behaviour"], "correctness": data["correctness"],
        "faithfulness": ("-" if data["faithfulness"] is None
                         else data["faithfulness"]),
        "relevant_passages": ("|".join(relevant) or "none"
                              if store.needs_document(row) else "-"),
        "comment": " ".join(str(data["comment"]).split()),
    }
    try:
        store.write_scores(run, scores)
    except PermissionError:       # Excel locks a file that is open
        return JSONResponse({"error": "Close scores.csv in Excel first"},
                            status_code=409)
    return JSONResponse({"saved": len(scores)})


app = Starlette(
    routes=[Route("/", page), Route("/nunito.woff2", font),
            Route("/api/rows", get_rows),
            Route("/api/score", save_score, methods=["POST"])],
    middleware=[Middleware(TrustedHostMiddleware,
                           allowed_hosts=["localhost", HOST])],
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", default="run1")
    run = parser.parse_args().run
    rows = in_scoring_order(store.read_raw(run))
    if not rows:
        raise SystemExit("First run: python -m evaluation.run_tests")
    address = f"http://localhost:{PORT}"
    print(f"{len(rows)} replies to score. Open {address}  "
          "(press Ctrl+C to stop)")
    threading.Timer(1, webbrowser.open, [address]).start()
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")
