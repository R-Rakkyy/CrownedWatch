import time

from fastapi import WebSocket


class Party:
    def __init__(self):
        self.media_id: int | None = None
        self.position = 0.0
        self.playing = False
        self.stamp = time.monotonic()
        self.clients: set[WebSocket] = set()

        # open player pages; other clients only follow the state
        self.players: set[WebSocket] = set()

        # every client -> {name, admin, info}.
        # info is what its player reports
        self.viewers: dict[WebSocket, dict] = {}

        # players whose picture is stalled -> user name (for display purposes)
        self.waiting: dict[WebSocket, str] = {}
        self.held = False

    def now(self) -> float:
        elapsed = time.monotonic() - self.stamp

        return self.position + (elapsed if self.playing else 0)

    def state(self, admin: bool) -> dict:
        viewers = {}

        for websocket, who in self.viewers.items():
            if websocket not in self.players:
                continue

            stalled = websocket in self.waiting or viewers.get(who["name"], {}).get("stalled", False)
            viewers[who["name"]] = {"name": who["name"], "stalled": stalled, **(who["info"] if admin else {})}

        return {
            "media_id": self.media_id,
            "position": self.now(),
            "playing": self.playing,
            "viewers": list(viewers.values()),
        }

    def describe(self, websocket: WebSocket, info: dict):
        who = self.viewers.get(websocket)

        if who:
            who["info"] = {
                "audio": str(info["audio"])[:60],
                "sub": str(info["sub"])[:60],
                "quality": str(info["quality"])[:30],
                "volume": min(max(int(info["volume"]), 0), 100),
            }

    def apply(self, message: dict):
        position = self.now()

        match message.get("type"):
            case "load":
                self.media_id = int(message["media_id"])
                self.playing = False
                self._forget_stalls()
                position = max(float(message.get("position", 0)), 0)

            case "unload":
                self.media_id = None
                self.playing = False
                self._forget_stalls()
                position = 0.0

            case "play":
                # with somebody waiting, play starts as soon as they are ready
                self.playing = not self.waiting
                self.held = bool(self.waiting)

            case "pause":
                self.playing = self.held = False

            case "seek":
                position = float(message["position"])

        self.position = position
        self.stamp = time.monotonic()

    def _forget_stalls(self):
        self.waiting.clear()
        self.held = False

    def stall(self, websocket: WebSocket, name: str, is_stalled: bool):
        if is_stalled and websocket in self.players:
            self.waiting[websocket] = name
            self._suspend()
        elif not is_stalled:
            self.waiting.pop(websocket, None)
            self._resume()

    def _suspend(self):
        if self.playing:
            self.position = self.now()
            self.stamp = time.monotonic()
            self.playing = False
            self.held = True

    def _resume(self):
        if self.held and not self.waiting:
            self.stamp = time.monotonic()
            self.playing = True
            self.held = False

    async def broadcast(self, admins_only: bool = False):
        states = {admin: self.state(admin) for admin in (False, True)}

        for websocket in list(self.clients):
            admin = self.viewers[websocket]["admin"]

            if admins_only and not admin:
                continue

            try:
                await websocket.send_json(states[admin])
            except Exception:
                self._drop(websocket)

    def _drop(self, websocket: WebSocket):
        self.clients.discard(websocket)
        self.players.discard(websocket)
        self.viewers.pop(websocket, None)

    async def join(self, websocket: WebSocket, player: bool, user: dict):
        self.clients.add(websocket)
        self.viewers[websocket] = {"name": user["name"], "admin": user["role"] == "admin", "info": {}}

        if player:
            self.players.add(websocket)

        if player:
            await self.broadcast() # the others see a new viewer
        else:
            await websocket.send_json(self.state(self.viewers[websocket]["admin"]))

    async def leave(self, websocket: WebSocket):
        was_player = websocket in self.players

        self._drop(websocket)
        self.waiting.pop(websocket, None)
        self._resume()

        if not was_player:
            return

        if not self.players and (self.playing or self.held): # no more players, stop
            self.apply({"type": "pause"})

        await self.broadcast()


party = Party()  # me asf when car = new car;
