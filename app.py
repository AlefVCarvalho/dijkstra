from flask import Flask, render_template, request, jsonify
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
    {"id": "robo", "name": "Robô", "src": "/static/avatars/robo.png"}
]

ITEMS = []

# steps = ordem de processamento do Dijkstra ate chegar ao destino.
# solution = caminho final mais curto reconstruido pelos anteriores.
MAPS = [
    {
        "title": "Tutorial - Mini Rota",
        "subtitle": "Aprenda a escolher o próximo nó, confirmar resposta e acompanhar o ranking.",
        "difficulty": "Tutorial",
        "start": "A",
        "target": "D",
        "steps": ["A", "B", "D"],
        "solution": ["A", "B", "D"],
        "nodes": {
            "A": {"x": 16, "y": 52, "label": "Origem"},
            "B": {"x": 48, "y": 28, "label": "Menor custo"},
            "C": {"x": 48, "y": 76, "label": "Rota longa"},
            "D": {"x": 82, "y": 52, "label": "Destino"}
        },
        "edges": [["A", "B", 2], ["A", "C", 5], ["B", "D", 3], ["C", "D", 2]]
    },
    {
        "title": "Rodada 1 - Aquecimento",
        "subtitle": "Fase fácil: escolha sempre o nó aberto com menor distância acumulada.",
        "difficulty": "Fácil",
        "start": "A",
        "target": "F",
        "steps": ["A", "C", "B", "D", "F"],
        "solution": ["A", "C", "B", "D", "F"],
        "nodes": {
            "A": {"x": 10, "y": 52, "label": "Depósito"},
            "B": {"x": 34, "y": 32, "label": "Bairro Norte"},
            "C": {"x": 34, "y": 76, "label": "Bairro Sul"},
            "D": {"x": 60, "y": 32, "label": "Atalho"},
            "E": {"x": 61, "y": 76, "label": "Centro"},
            "F": {"x": 88, "y": 52, "label": "Cliente"}
        },
        "edges": [
            ["A", "B", 4], ["A", "C", 2], ["C", "B", 1], ["B", "D", 3],
            ["C", "E", 6], ["B", "E", 5], ["D", "F", 2], ["E", "F", 3]
        ]
    },
    {
        "title": "Rodada 2 - Rede com Retrocesso",
        "subtitle": "Fase difícil: o próximo nó pode estar visualmente para trás no mapa.",
        "difficulty": "Difícil",
        "start": "S",
        "target": "T",
        "steps": ["S", "B", "D", "F", "T"],
        "solution": ["S", "B", "D", "F", "T"],
        "nodes": {
            "S": {"x": 8, "y": 50, "label": "Servidor S"},
            "A": {"x": 25, "y": 20, "label": "Roteador A"},
            "B": {"x": 25, "y": 78, "label": "Roteador B"},
            "C": {"x": 48, "y": 18, "label": "Roteador C"},
            "D": {"x": 49, "y": 72, "label": "Roteador D"},
            "E": {"x": 68, "y": 34, "label": "Roteador E"},
            "F": {"x": 70, "y": 78, "label": "Roteador F"},
            "T": {"x": 91, "y": 36, "label": "Destino T"}
        },
        "edges": [
            ["S", "A", 2], ["S", "B", 5], ["A", "C", 2], ["A", "D", 7, {"dx": -4, "dy": 2}],
            ["C", "E", 2, {"dx": -4, "dy": -8}], ["C", "T", 9, {"dx": 0, "dy": -10}], ["B", "D", 1], ["B", "E", 4, {"dx": 4, "dy": 8}],
            ["D", "F", 2, {"dx": -3, "dy": 8}], ["D", "E", 2, {"dx": 6, "dy": 0}], ["E", "T", 4, {"dx": 5, "dy": 8}], ["F", "T", 1, {"dx": 2, "dy": 12}]
        ]
    },
    {
        "title": "Rodada 3 - Malha Crítica",
        "subtitle": "Fase muito difícil: vários nós parecem promissores, mas a fila de prioridade decide.",
        "difficulty": "Muito difícil",
        "start": "P",
        "target": "Z",
        "steps": ["P", "B", "E", "C", "F", "H", "Z"],
        "solution": ["P", "B", "E", "C", "F", "H", "Z"],
        "nodes": {
            "P": {"x": 7, "y": 50, "label": "Porto"},
            "A": {"x": 21, "y": 24, "label": "Hub A"},
            "B": {"x": 21, "y": 76, "label": "Hub B"},
            "D": {"x": 42, "y": 22, "label": "Centro D"},
            "E": {"x": 42, "y": 78, "label": "Centro E"},
            "C": {"x": 58, "y": 52, "label": "Base C"},
            "G": {"x": 73, "y": 22, "label": "Base G"},
            "F": {"x": 72, "y": 78, "label": "Base F"},
            "H": {"x": 84, "y": 49, "label": "Hub H"},
            "Z": {"x": 94, "y": 69, "label": "Destino Z"}
        },
        "edges": [
            ["P", "A", 1, {"dx": -5, "dy": -4}], ["P", "B", 4, {"dx": -5, "dy": 4}], ["P", "C", 7, {"dx": 0, "dy": 14}],
            ["A", "D", 3, {"dx": 1, "dy": -12}], ["A", "E", 8, {"dx": -9, "dy": 0}],
            ["B", "E", 1, {"dx": 0, "dy": 14}], ["B", "F", 7, {"dx": 2, "dy": 16}], ["B", "D", 5, {"dx": -9, "dy": -4}],
            ["D", "G", 5, {"dx": 0, "dy": -12}], ["D", "F", 4, {"dx": -9, "dy": -8}],
            ["E", "C", 1, {"dx": -6, "dy": 9}], ["E", "H", 6, {"dx": 3, "dy": 10}],
            ["C", "F", 1, {"dx": 8, "dy": -2}], ["F", "H", 2, {"dx": -9, "dy": -10}], ["F", "Z", 9, {"dx": 1, "dy": 15}],
            ["G", "Z", 3, {"dx": 8, "dy": -8}], ["H", "Z", 2, {"dx": 6, "dy": -9}]
        ]
    }
]

SPEED_BONUSES = [50, 40, 30, 20, 10]


def new_state():
    return {
        "code": str(random.randint(1000, 9999)),
        "status": "lobby",  # lobby, answer, reveal, complete, ranking, finished
        "map_index": 0,
        "step_index": 0,
        "players": {},
        "answers": {},
        "created_at": datetime.now().isoformat(timespec="seconds")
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
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip not in ips and not ip.startswith("127."):
            ips.append(ip)
    except Exception:
        pass
    return ips


def current_map():
    return MAPS[STATE["map_index"]]


def current_expected():
    game = current_map()
    next_index = STATE["step_index"] + 1
    if next_index < len(game["steps"]):
        return game["steps"][next_index]
    return None


def current_node():
    game = current_map()
    return game["steps"][STATE["step_index"]]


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
    return [{"node": k, "count": v, "percent": round((v / total) * 100, 1)} for k, v in sorted(counts.items())]




def candidate_nodes(map_index=None, step_index=None):
    if map_index is None:
        map_index = STATE["map_index"]
    if step_index is None:
        step_index = STATE["step_index"]
    game = MAPS[map_index]
    if step_index >= len(game["steps"]) - 1:
        return []
    current = game["steps"][step_index]
    processed = set(game["steps"][:step_index + 1])
    candidates = []
    for edge in game["edges"]:
        a, b = edge[0], edge[1]
        other = None
        if a == current and b not in processed:
            other = b
        elif b == current and a not in processed:
            other = a
        if other and other not in candidates:
            candidates.append(other)
    return candidates

def public_state(player_id=None):
    game = current_map()
    key = answer_key()
    answers_for_step = STATE["answers"].get(key, {})
    valid_player = bool(player_id and player_id in STATE["players"])
    invalid_player = bool(player_id and not valid_player)
    player_answer = answers_for_step.get(player_id) if valid_player else None
    all_answered = len(STATE["players"]) > 0 and len(answers_for_step) >= len(STATE["players"])
    is_last_step = STATE["step_index"] >= len(game["steps"]) - 2
    processed_nodes = game["steps"][:STATE["step_index"] + 1]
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
        "processedNodes": processed_nodes,
        "candidateNodes": candidate_nodes(),
        "progressPercent": round((STATE["step_index"] / max(1, len(game["steps"]) - 1)) * 100, 1),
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
        "items": ITEMS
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
    item = "none"
    valid_avatars = {a["id"] for a in AVATARS}
    if avatar not in valid_avatars:
        avatar = "anjinho"
    # Em rede local, o código da sala é opcional.
    # Se o jogador informar um código, ele precisa bater com a sala atual.
    if code and code != STATE["code"]:
        return jsonify({"ok": False, "error": "Código da sala inválido."}), 400
    player_id = str(random.randint(100000, 999999))
    while player_id in STATE["players"]:
        player_id = str(random.randint(100000, 999999))
    avatar_src = next((a["src"] for a in AVATARS if a["id"] == avatar), "/static/avatars/anjinho.png")
    item_src = ""
    STATE["players"][player_id] = {
        "id": player_id, "name": name, "score": 0, "correct": 0, "wrong": 0,
        "speedBonus": 0,
        "avatar": avatar, "avatarSrc": avatar_src, "item": item, "itemSrc": item_src
    }
    return jsonify({"ok": True, "playerId": player_id, "state": public_state(player_id)})


@app.route("/api/restart_game", methods=["POST"])
def api_restart_game():
    STATE["status"] = "lobby"
    STATE["map_index"] = 0
    STATE["step_index"] = 0
    STATE["answers"] = {}
    for p in STATE["players"].values():
        p["score"] = 0
        p["correct"] = 0
        p["wrong"] = 0
        p["speedBonus"] = 0
    return jsonify(public_state())


@app.route("/api/start", methods=["POST"])
def api_start():
    if STATE["status"] in ["lobby", "ranking", "finished"]:
        if STATE["status"] == "finished":
            return jsonify({"ok": False, "error": "Jogo finalizado. Reinicie a sala."}), 400
        STATE["status"] = "answer"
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

    allowed_nodes = candidate_nodes(map_index, step_index)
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
        "speedBonus": speed_bonus
    }
    return jsonify({"ok": True, "state": public_state(player_id)})


@app.route("/api/reveal", methods=["POST"])
def api_reveal():
    if STATE["status"] == "answer":
        game = current_map()
        if STATE["step_index"] >= len(game["steps"]) - 2:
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
        game = current_map()
        STATE["step_index"] = len(game["steps"]) - 1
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
