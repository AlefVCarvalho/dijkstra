from flask import Flask, render_template, request, jsonify
import math
import random
import socket
from datetime import datetime

app = Flask(__name__)

AVATARS = [
    {"id": "anjinho", "name": "Anjinho", "src": "/static/avatars/anjinho.png"},
    {"id": "fada", "name": "Fada", "src": "/static/avatars/fada.png"},
    {"id": "cientista", "name": "Cientista", "src": "/static/avatars/cientista.png"},
    {"id": "vampiro", "name": "Vampiro", "src": "/static/avatars/vampiro.png"},
    {"id": "princesa", "name": "Princesa", "src": "/static/avatars/princesa.png"},
    {"id": "mago", "name": "Mago", "src": "/static/avatars/mago.png"},
    {"id": "zumbi", "name": "Zumbi", "src": "/static/avatars/zumbi.png"},
    {"id": "pirata", "name": "Pirata", "src": "/static/avatars/pirata.png"},
    {"id": "ninja", "name": "Ninja", "src": "/static/avatars/ninja.png"},
    {"id": "robo", "name": "Robô", "src": "/static/avatars/robo.png"},
]

ITEMS = []

MAPS = [
    {
        "title": "Nível 1 - Grafo Base",
        "subtitle": "Siga o Dijkstra passo a passo usando a tabela de distâncias.",
        "difficulty": "Fácil",
        "start": "A",
        "target": "E",
        "tieBreak": "Em caso de empate, escolha o vértice em ordem alfabética.",
        "vertexOrder": ["A", "B", "C", "D", "E"],
        "nodes": {
            "A": {"x": 12, "y": 49, "label": ""},
            "B": {"x": 35, "y": 80, "label": ""},
            "C": {"x": 35, "y": 22, "label": ""},
            "D": {"x": 56, "y": 49, "label": ""},
            "E": {"x": 88, "y": 49, "label": ""},
        },
        "edges": [
            ["A", "C", 2, {"dx": -7, "dy": -5}],
            ["C", "D", 3, {"dx": 4, "dy": -6}],
            ["A", "D", 5, {"dx": -3, "dy": -7}],
            ["A", "B", 6, {"dx": -3, "dy": 8}],
            ["D", "E", 8, {"dx": 4, "dy": -5}],
            ["B", "E", 9, {"dx": 3, "dy": 9}],
        ],
    },
    {
        "title": "Nível 2 - Atualizações de Distância",
        "subtitle": "Observe como as relaxações mudam a tabela e a ordem da fila.",
        "difficulty": "Intermediário",
        "start": "A",
        "target": "E",
        "tieBreak": "Em caso de empate, escolha o vértice em ordem alfabética.",
        "vertexOrder": ["A", "B", "C", "D", "E"],
        "nodes": {
            "A": {"x": 14, "y": 22, "label": ""},
            "B": {"x": 14, "y": 80, "label": ""},
            "C": {"x": 42, "y": 28, "label": ""},
            "D": {"x": 42, "y": 79, "label": ""},
            "E": {"x": 78, "y": 50, "label": ""},
        },
        "edges": [
            ["A", "C", 3, {"dx": -1, "dy": -7}],
            ["A", "B", 4, {"dx": -8, "dy": 0}],
            ["B", "C", 5, {"dx": -5, "dy": 1}],
            ["B", "D", 2, {"dx": -6, "dy": 7}],
            ["C", "D", 1, {"dx": 3, "dy": 0}],
            ["C", "E", 3, {"dx": 4, "dy": -4}],
            ["D", "E", 4, {"dx": 4, "dy": 5}],
        ],
    },
    {
        "title": "Nível 3 - Custos Maiores",
        "subtitle": "Acompanhe a fila de prioridades e o predecessor correto até o destino.",
        "difficulty": "Difícil",
        "start": "A",
        "target": "E",
        "tieBreak": "Em caso de empate, escolha o vértice em ordem alfabética.",
        "vertexOrder": ["A", "B", "C", "D", "E"],
        "nodes": {
            "A": {"x": 10, "y": 50, "label": ""},
            "B": {"x": 34, "y": 18, "label": ""},
            "C": {"x": 34, "y": 82, "label": ""},
            "D": {"x": 60, "y": 18, "label": ""},
            "E": {"x": 86, "y": 50, "label": ""},
        },
        "edges": [
            ["A", "B", 10, {"dx": -7, "dy": -6}],
            ["A", "C", 30, {"dx": -7, "dy": 8}],
            ["B", "C", 20, {"dx": -6, "dy": 4}],
            ["B", "D", 15, {"dx": -1, "dy": -7}],
            ["C", "D", 8, {"dx": 3, "dy": -2}],
            ["D", "E", 40, {"dx": 5, "dy": -7}],
            ["C", "E", 40, {"dx": 5, "dy": 7}],
        ],
    },
]

SPEED_BONUSES = [50, 40, 30, 20, 10]


def distance_label(value):
    if value == math.inf:
        return "∞"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def snapshot_from_state(vertex_order, distances, predecessors, visited):
    frontier = [v for v in vertex_order if v not in visited and distances[v] != math.inf]
    return {
        "distances": {v: distance_label(distances[v]) for v in vertex_order},
        "rawDistances": {v: None if distances[v] == math.inf else distances[v] for v in vertex_order},
        "predecessors": {v: predecessors[v] for v in vertex_order},
        "visited": visited[:],
        "frontier": frontier,
        "lastProcessed": visited[-1] if visited else None,
    }


def prepare_map(game):
    vertex_order = game.get("vertexOrder") or list(game["nodes"].keys())
    order_index = {v: i for i, v in enumerate(vertex_order)}
    graph = {v: [] for v in vertex_order}
    for edge in game["edges"]:
        a, b, w = edge[0], edge[1], edge[2]
        graph[a].append((b, w))
        graph[b].append((a, w))
    for v in graph:
        graph[v].sort(key=lambda item: order_index[item[0]])

    start = game["start"]
    target = game["target"]
    distances = {v: math.inf for v in vertex_order}
    predecessors = {v: "" for v in vertex_order}
    distances[start] = 0
    predecessors[start] = "-"

    game["graph"] = graph
    game["initialTable"] = snapshot_from_state(vertex_order, distances, predecessors, [])

    unvisited = set(vertex_order)
    visited = []
    steps = []
    snapshots = []

    while unvisited:
        reachable = [v for v in unvisited if distances[v] != math.inf]
        if not reachable:
            break
        current = min(reachable, key=lambda v: (distances[v], order_index[v]))
        unvisited.remove(current)
        visited.append(current)
        steps.append(current)

        for neighbor, weight in graph[current]:
            if neighbor not in unvisited:
                continue
            alt = distances[current] + weight
            if alt < distances[neighbor]:
                distances[neighbor] = alt
                predecessors[neighbor] = current

        snapshots.append(snapshot_from_state(vertex_order, distances, predecessors, visited))
        if current == target:
            break

    # Reconstrói o caminho final usando os predecessores finais.
    if target in steps and (predecessors[target] or target == start):
        path = [target]
        while path[-1] != start:
            prev = snapshots[-1]["predecessors"][path[-1]]
            if not prev or prev == "-":
                break
            path.append(prev)
        path.reverse()
    else:
        path = [start]

    game["steps"] = steps
    game["snapshots"] = snapshots
    game["solution"] = path
    return game


MAPS = [prepare_map(game) for game in MAPS]


def new_state():
    return {
        "code": str(random.randint(1000, 9999)),
        "status": "lobby",  # lobby, answer, reveal, complete, ranking, finished
        "map_index": 0,
        "step_index": 0,
        "players": {},
        "answers": {},
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }


STATE = new_state()


def local_ips():
    ips = []
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None):
            ip = info[4][0]
            if ":" not in ip and not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        if ip not in ips and not ip.startswith("127."):
            ips.append(ip)
    except Exception:
        pass
    return ips


def current_map():
    return MAPS[STATE["map_index"]]


def current_node():
    game = current_map()
    idx = min(STATE["step_index"], len(game["steps"]) - 1)
    return game["steps"][idx]


def current_expected():
    game = current_map()
    next_index = STATE["step_index"] + 1
    if next_index < len(game["steps"]):
        return game["steps"][next_index]
    return None


def current_snapshot(game=None, step_index=None, status=None):
    game = game or current_map()
    if step_index is None:
        step_index = STATE["step_index"]
    if status is None:
        status = STATE["status"]
    if status == "lobby":
        return game["initialTable"]
    if not game["snapshots"]:
        return game["initialTable"]
    idx = min(max(step_index, 0), len(game["snapshots"]) - 1)
    return game["snapshots"][idx]


def processed_nodes(game=None, step_index=None, status=None):
    snapshot = current_snapshot(game=game, step_index=step_index, status=status)
    return snapshot["visited"]


def candidate_nodes(map_index=None, step_index=None, status=None):
    if map_index is None:
        game = current_map()
        step_index = STATE["step_index"] if step_index is None else step_index
        status = STATE["status"] if status is None else status
    else:
        game = MAPS[map_index]
        step_index = 0 if step_index is None else step_index
        status = "answer" if status is None else status
    snapshot = current_snapshot(game=game, step_index=step_index, status=status)
    return snapshot["frontier"]


def answer_key(map_index=None, step_index=None):
    if map_index is None:
        map_index = STATE["map_index"]
    if step_index is None:
        step_index = STATE["step_index"]
    return f"{map_index}:{step_index}"


def ranking():
    players = list(STATE["players"].values())
    players.sort(key=lambda p: (-p["score"], -p["correct"], p["wrong"], p["name"].lower()))
    return players


def answer_stats():
    key = answer_key()
    answers = STATE["answers"].get(key, {})
    counts = {}
    for ans in answers.values():
        node = ans["node"]
        counts[node] = counts.get(node, 0) + 1
    total = max(1, len(answers))
    return [
        {"node": node, "count": count, "percent": round((count / total) * 100, 1)}
        for node, count in sorted(counts.items())
    ]


def public_state(player_id=None):
    game = current_map()
    key = answer_key()
    answers_for_step = STATE["answers"].get(key, {})
    valid_player = bool(player_id and player_id in STATE["players"])
    invalid_player = bool(player_id and not valid_player)
    player_answer = answers_for_step.get(player_id) if valid_player else None
    all_answered = len(STATE["players"]) > 0 and len(answers_for_step) >= len(STATE["players"])
    snapshot = current_snapshot(game=game)
    processed = snapshot["visited"]
    is_last_step = STATE["step_index"] >= len(game["steps"]) - 2
    progress_base = max(1, len(game["steps"]) - 1)
    progress_value = min(STATE["step_index"], progress_base)
    return {
        "code": STATE["code"],
        "status": STATE["status"],
        "mapIndex": STATE["map_index"],
        "stepIndex": STATE["step_index"],
        "totalMaps": len(MAPS),
        "map": game,
        "currentNode": current_node(),
        "expected": current_expected(),
        "isLastStep": is_last_step,
        "totalSteps": len(game["steps"]) - 1,
        "processedNodes": processed,
        "candidateNodes": candidate_nodes(status=STATE["status"]),
        "progressPercent": round((progress_value / progress_base) * 100, 1),
        "playersCount": len(STATE["players"]),
        "answeredCount": len(answers_for_step),
        "allAnswered": all_answered,
        "player": STATE["players"].get(player_id) if valid_player else None,
        "playerAnswer": player_answer,
        "invalidPlayer": invalid_player,
        "ranking": ranking(),
        "stats": answer_stats(),
        "ips": local_ips(),
        "avatars": AVATARS,
        "items": ITEMS,
        "table": snapshot,
        "tieBreak": game.get("tieBreak", ""),
    }


@app.route("/")
def player_page():
    return render_template("index.html", avatars=AVATARS)


@app.route("/host")
def host_page():
    return render_template("host.html")


@app.route("/api/state")
def api_state():
    return jsonify(public_state(request.args.get("player_id")))


@app.route("/api/reset", methods=["POST"])
def api_reset():
    global STATE
    STATE = new_state()
    return jsonify(public_state())


@app.route("/api/join", methods=["POST"])
def api_join():
    data = request.get_json(force=True)
    name = (data.get("name") or "").strip()[:24]
    if not name:
        return jsonify({"ok": False, "error": "Informe seu nome de jogador."}), 400
    code = str(data.get("code") or "").strip()
    avatar = str(data.get("avatar") or "anjinho").strip()
    valid_avatars = {a["id"] for a in AVATARS}
    if avatar not in valid_avatars:
        avatar = "anjinho"
    if code and code != STATE["code"]:
        return jsonify({"ok": False, "error": "Código da sala inválido."}), 400
    player_id = str(random.randint(100000, 999999))
    while player_id in STATE["players"]:
        player_id = str(random.randint(100000, 999999))
    avatar_src = next((a["src"] for a in AVATARS if a["id"] == avatar), "/static/avatars/anjinho.png")
    STATE["players"][player_id] = {
        "id": player_id,
        "name": name,
        "score": 0,
        "correct": 0,
        "wrong": 0,
        "speedBonus": 0,
        "avatar": avatar,
        "avatarSrc": avatar_src,
        "item": "none",
        "itemSrc": "",
    }
    return jsonify({"ok": True, "playerId": player_id, "state": public_state(player_id)})


@app.route("/api/restart_game", methods=["POST"])
def api_restart_game():
    STATE["status"] = "lobby"
    STATE["map_index"] = 0
    STATE["step_index"] = 0
    STATE["answers"] = {}
    for player in STATE["players"].values():
        player["score"] = 0
        player["correct"] = 0
        player["wrong"] = 0
        player["speedBonus"] = 0
    return jsonify(public_state())


@app.route("/api/start", methods=["POST"])
def api_start():
    if STATE["status"] in ["lobby", "ranking"]:
        STATE["status"] = "answer"
    elif STATE["status"] == "finished":
        return jsonify({"ok": False, "error": "Jogo finalizado. Reinicie a sala."}), 400
    return jsonify(public_state())


@app.route("/api/submit", methods=["POST"])
def api_submit():
    data = request.get_json(force=True)
    player_id = str(data.get("playerId") or "")
    node = str(data.get("node") or "")
    map_index = int(data.get("mapIndex", -1))
    step_index = int(data.get("stepIndex", -1))

    if STATE["status"] != "answer":
        return jsonify({"ok": False, "error": "A rodada não está aberta para respostas."}), 400
    if player_id not in STATE["players"]:
        return jsonify({"ok": False, "error": "Jogador não encontrado."}), 400
    if map_index != STATE["map_index"] or step_index != STATE["step_index"]:
        return jsonify({"ok": False, "error": "Resposta fora da etapa atual."}), 400

    key = answer_key(map_index, step_index)
    STATE["answers"].setdefault(key, {})
    if player_id in STATE["answers"][key]:
        return jsonify({"ok": False, "error": "Resposta já registrada."}), 400

    allowed_nodes = candidate_nodes(map_index=map_index, step_index=step_index, status="answer")
    if node not in allowed_nodes:
        return jsonify({"ok": False, "error": "Nó inválido para a etapa atual."}), 400

    answer_order = len(STATE["answers"][key])
    expected = current_expected()
    correct = node == expected
    player = STATE["players"][player_id]
    speed_bonus = 0
    if correct:
        speed_bonus = SPEED_BONUSES[answer_order] if answer_order < len(SPEED_BONUSES) else 0
        player["score"] += 100 + speed_bonus
        player["correct"] += 1
        player["speedBonus"] = player.get("speedBonus", 0) + speed_bonus
    else:
        player["score"] = max(0, player["score"] - 20)
        player["wrong"] += 1

    STATE["answers"][key][player_id] = {
        "node": node,
        "correct": correct,
        "mapIndex": map_index,
        "stepIndex": step_index,
        "order": answer_order + 1,
        "speedBonus": speed_bonus,
    }
    return jsonify({"ok": True, "state": public_state(player_id)})


@app.route("/api/reveal", methods=["POST"])
def api_reveal():
    if STATE["status"] == "answer":
        game = current_map()
        if STATE["step_index"] >= len(game["steps"]) - 2:
            STATE["step_index"] += 1
            STATE["status"] = "complete"
        else:
            STATE["status"] = "reveal"
    return jsonify(public_state())


@app.route("/api/next", methods=["POST"])
def api_next():
    if STATE["status"] == "reveal":
        STATE["step_index"] += 1
        STATE["status"] = "answer"
    elif STATE["status"] == "complete":
        STATE["status"] = "ranking"
    elif STATE["status"] == "ranking":
        if STATE["map_index"] < len(MAPS) - 1:
            STATE["map_index"] += 1
            STATE["step_index"] = 0
            STATE["status"] = "answer"
        else:
            STATE["status"] = "finished"
    return jsonify(public_state())


if __name__ == "__main__":
    print("\nDijkstra Race Python iniciado")
    print("Apresentador: http://localhost:5000/host")
    ips = local_ips()
    if ips:
        print("Jogadores na mesma rede:")
        for ip in ips:
            print(f"  http://{ip}:5000/")
    else:
        print("Nao foi possivel detectar IP local. Use ipconfig para localizar o IPv4.")
    print("\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
