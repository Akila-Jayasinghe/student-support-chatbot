"""The web server of the student support chatbot.

Start it from the project folder:  python app.py
The page itself is in the "web" folder: index.html, style.css and app.js.
The name of the chatbot comes from src/config.py.
"""

import json
import mimetypes
import queue
import threading
import webbrowser

import uvicorn
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import (HTMLResponse, JSONResponse,
                                 StreamingResponse)
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from src import config
from src.llm import ModelError
from src.pipeline import Chatbot

HOST, PORT = "127.0.0.1", 8000   # only this computer can open the page
MAX_LENGTH = 500                 # characters in one message

# Some Windows computers have wrong types for these files
for ending, kind in ((".css", "text/css"), (".js", "text/javascript"),
                     (".svg", "image/svg+xml"), (".woff2", "font/woff2")):
    mimetypes.add_type(kind, ending)

chatbot = None                   # loaded once, when the server starts


class LiveTrace(list):
    """A trace that also sends every new step to the page."""

    def __init__(self, events):
        super().__init__()
        self.events = events

    def append(self, item):
        super().append(item)
        self.events.put({"step": item[0]})


def as_data(result, ontology):
    """Turn a result into plain data for the page."""
    fields = ("title", "label", "heading", "text", "published", "url")
    return {
        "kind": result.kind,
        "text": result.text,
        "sources": [{"number": number, **{name: passage[name]
                                          for name in fields}}
                    for number, passage in result.sources],
        "referrals": [{"title": service.title, "contact": service.contact}
                      for service in result.referrals],
        "trace": list(result.trace),
        "seconds": round(result.seconds, 1),
        "language": result.language,
        "english": result.english,
        "ontology": ontology,
    }


def answer(message, earlier, ontology, events):
    """Ask the chatbot, and put every event in the queue."""
    try:
        result = chatbot.ask(message, earlier, ontology,
                             trace=LiveTrace(events))
        events.put({"result": as_data(result, ontology)})
    except Exception as problem:      # the page must always get an answer  # noqa: BLE001
        print("Error:", repr(problem))
        events.put({"failed": True})
    events.put(None)                  # nothing more will come


def prepare_translation():
    try:
        chatbot.translator.load()
    except ModelError as problem:     # English still works without it
        print(f"Sinhala and Tamil do not work yet. {problem}")


def lines(events):
    """Send the events to the page, one JSON object on each line."""
    while (event := events.get()) is not None:
        yield json.dumps(event, ensure_ascii=False) + "\n"


def start_page(request):
    """Send the page with the name of the chatbot in it."""
    page = (config.ROOT / "web" / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(page.replace("{{name}}", config.NAME["en"]))


async def ask(request):
    """Receive one message, and stream the steps and then the reply."""
    if "application/json" not in request.headers.get("content-type", ""):
        return JSONResponse({"error": "JSON expected"}, status_code=415)
    try:
        data = await request.json()
        message = str(data["message"]).strip()
        earlier = str(data.get("earlier") or "")[:MAX_LENGTH] or None
        ontology = bool(data.get("ontology", True))
    except (ValueError, KeyError, TypeError, AttributeError):
        return JSONResponse({"error": "No message"}, status_code=400)
    if not 0 < len(message) <= MAX_LENGTH:
        return JSONResponse({"error": "Wrong length"}, status_code=400)
    events = queue.Queue()
    threading.Thread(target=answer, daemon=True,
                     args=(message, earlier, ontology, events)).start()
    return StreamingResponse(lines(events), media_type="application/x-ndjson")


app = Starlette(
    routes=[
        Route("/", start_page),
        Route("/index.html", start_page),
        Route("/api/ask", ask, methods=["POST"]),
        Mount("/", StaticFiles(directory=config.ROOT / "web", html=True)),
    ],
    middleware=[Middleware(TrustedHostMiddleware,
                           allowed_hosts=["localhost", HOST])],
)


if __name__ == "__main__":
    print("Loading the chatbot. This takes a few seconds...")
    chatbot = Chatbot()
    address = f"http://localhost:{PORT}"
    print(f"Ready. Open {address}  (press Ctrl+C to stop)")
    threading.Timer(1, webbrowser.open, [address]).start()
    # Load the translation model while the student reads the page
    threading.Thread(target=prepare_translation, daemon=True).start()
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")
