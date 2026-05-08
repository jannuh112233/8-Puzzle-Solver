import streamlit as st
import random
import time
import heapq
import math
from collections import deque

st.set_page_config(
    page_title="8-PUZZLE SOLVER",
    layout="wide"
)

st.markdown("""
<style>
    .stApp { background-color: #0f1116; color: #ffffff !important; font-family: 'Segoe UI', sans-serif; }
    
    h1 { color: #ff80ab !important; text-transform: uppercase; letter-spacing: 3px; text-align: center !important; font-weight: 900 !important; font-size: 50px !important; margin-bottom: 20px !important;}
    h2, h3, .stSubheader { color: #ff80ab !important; text-align: center !important; font-weight: 700 !important; text-transform: uppercase; }
    
    label, .stMetric label, .stTabs [data-baseweb="tab"], p, .stMarkdown, .stInfo, .stTab, span {
        color: #ffffff !important;
        font-weight: 600 !important;
    }

    /* SIDEBAR STYLING */
    [data-testid="stSidebar"] { background-color: #1a1d24 !important; border-right: 1px solid #3d3d3d; }
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"],
    [data-testid="stSidebar"] .stNumberInput input,
    [data-testid="stSidebar"] .stTextInput input {
        background-color: #f0f2f6 !important; 
        color: #000000 !important; 
        -webkit-text-fill-color: #000000 !important;
        font-weight: 700 !important;
    }

    .stTextInput input {
        background-color: #1f232b !important;
        color: #ff80ab !important;
        border: 1px solid #ff80ab !important;
        text-align: center;
        font-size: 18px !important;
        font-weight: 700 !important;
        -webkit-text-fill-color: #ff80ab !important;
    }

    .puzzle-container {
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        background: #1a1d24; padding: 15px; border-radius: 12px; border: 2px solid #3d3d3d;
        width: fit-content; margin: 0 auto;
    }
    .puzzle-row { display: flex; gap: 8px; margin-bottom: 8px; }
    .tile {
        width: 80px; height: 80px; background-color: #d81b60; color: white !important;
        display: flex; align-items: center; justify-content: center;
        font-size: 32px; font-weight: 800; border-radius: 8px;
    }
    .blank { background-color: #252932; color: transparent !important; }

    .stButton {
        margin-top: 15px !important;
        display: flex; justify-content: center;
    }
    .stButton > button {
        background-color: #d81b60 !important; color: white !important;
        border-radius: 30px !important; padding: 10px 40px !important;
        font-weight: bold !important; font-size: 18px !important;
        border: 2px solid #ff80ab !important; min-width: 250px;
    }
    .stButton > button:hover { background-color: #ff80ab !important; color: #0f1116 !important; }

    [data-testid="stMetricValue"] { color: #ff80ab !important; font-size: 32px !important; font-weight: 800 !important; }
</style>
""", unsafe_allow_html=True)

GOAL_STATE = "123456780"
GOAL_POS = {val: (i//3, i%3) for i, val in enumerate(GOAL_STATE)}
MOVES = {0:[1,3], 1:[0,2,4], 2:[1,5], 3:[0,4,6], 4:[1,3,5,7], 5:[2,4,8], 6:[3,7], 7:[4,6,8], 8:[5,7]}

def h_manhattan(state):
    dist = 0
    for i, char in enumerate(state):
        if char != '0':
            r, c = i // 3, i % 3
            gr, gc = GOAL_POS[char]
            dist += abs(r - gr) + abs(c - gc)
    return dist

def h_euclidean(state):
    dist = 0
    for i, char in enumerate(state):
        if char != '0':
            r, c = i // 3, i % 3
            gr, gc = GOAL_POS[char]
            dist += math.sqrt((r-gr)**2 + (c-gc)**2)
    return dist

def h_linear_conflict(state):
    md = h_manhattan(state)
    conflicts = 0
    for r in range(3):
        row = [state[r*3 + c] for c in range(3)]
        for i in range(3):
            for j in range(i+1, 3):
                if row[i] != '0' and row[j] != '0':
                    if GOAL_POS[row[i]][0] == r and GOAL_POS[row[j]][0] == r:
                        if GOAL_POS[row[i]][1] > GOAL_POS[row[j]][1]: conflicts += 1
    for c in range(3):
        col = [state[r*3 + c] for r in range(3)]
        for i in range(3):
            for j in range(i+1, 3):
                if col[i] != '0' and col[j] != '0':
                    if GOAL_POS[col[i]][1] == c and GOAL_POS[col[j]][1] == c:
                        if GOAL_POS[col[i]][0] > GOAL_POS[col[j]][0]: conflicts += 1
    return md + (2 * conflicts)

def solve_bfs(start):
    queue = deque([(start, [])]); visited = set(); order = []
    while queue:
        curr, path = queue.popleft()
        if curr in visited: continue
        visited.add(curr); order.append(curr)
        if curr == GOAL_STATE: return path + [curr], order
        z = curr.index('0')
        for m in MOVES[z]:
            lst = list(curr); lst[z], lst[m] = lst[m], lst[z]; nxt = "".join(lst)
            if nxt not in visited: queue.append((nxt, path + [curr]))
    return None, order

def solve_dfs(start, limit):
    stack = [(start, [])]; visited = {}; order = []
    while stack:
        curr, path = stack.pop()
        if curr == GOAL_STATE: return path + [curr], order
        if curr in visited and len(path) >= visited[curr]: continue
        visited[curr] = len(path); order.append(curr)
        if len(path) < limit:
            z = curr.index('0')
            for m in MOVES[z]:
                lst = list(curr); lst[z], lst[m] = lst[m], lst[z]; nxt = "".join(lst)
                stack.append((nxt, path + [curr]))
    return None, order

def solve_greedy(start, h_func):
    pq = [(h_func(start), start, [])]; visited = set(); order = []
    while pq:
        h, curr, path = heapq.heappop(pq)
        if curr in visited: continue
        visited.add(curr); order.append(curr)
        if curr == GOAL_STATE: return path + [curr], order
        z = curr.index('0')
        for m in MOVES[z]:
            lst = list(curr); lst[z], lst[m] = lst[m], lst[z]; nxt = "".join(lst)
            if nxt not in visited: heapq.heappush(pq, (h_func(nxt), nxt, path + [curr]))
    return None, order

def solve_astar(start, h_func):
    pq = [(h_func(start), 0, start, [])]; visited = {}; order = []
    while pq:
        f, g, curr, path = heapq.heappop(pq)
        if curr in visited and g >= visited[curr]: continue
        visited[curr] = g; order.append(curr)
        if curr == GOAL_STATE: return path + [curr], order
        z = curr.index('0')
        for m in MOVES[z]:
            lst = list(curr); lst[z], lst[m] = lst[m], lst[z]; nxt = "".join(lst); new_g = g + 1
            if nxt not in visited or new_g < visited[nxt]:
                heapq.heappush(pq, (new_g + h_func(nxt), new_g, nxt, path + [curr]))
    return None, order

def is_solvable(state):
    flat = [int(x) for x in state if x != '0']
    inversions = sum(1 for i in range(len(flat)) for j in range(i + 1, len(flat)) if flat[i] > flat[j])
    return inversions % 2 == 0

def get_random_state():
    digits = list("123456780")
    while True:
        random.shuffle(digits)
        state = "".join(digits)
        if is_solvable(state) and state != GOAL_STATE: return state

def render_board(state):
    html = '<div class="puzzle-container">'
    for i in range(0, 9, 3):
        html += '<div class="puzzle-row">'
        for j in range(3):
            val = state[i+j]; cls = "tile blank" if val == '0' else "tile"; txt = "" if val == '0' else val
            html += f'<div class="{cls}">{txt}</div>'
        html += '</div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)

if "init_state" not in st.session_state: st.session_state.init_state = "123045678"
if "sol_path" not in st.session_state: st.session_state.sol_path = None
if "all_visited" not in st.session_state: st.session_state.all_visited = None
if "solve_time" not in st.session_state: st.session_state.solve_time = 0.0

with st.sidebar:
    st.header("⚙️ Configuration")
    algo_name = st.selectbox("Search Strategy", ["A* Search", "Greedy Best-First Search", "Breadth-First Search", "Depth-First Search"])
    
    h_func = None
    if algo_name in ["A* Search", "Greedy Best-First Search"]:
        h_choice = st.selectbox("Heuristic Method", ["Manhattan Distance", "Euclidean Distance", "Linear Conflict"])
        if h_choice == "Manhattan Distance": h_func = h_manhattan
        elif h_choice == "Euclidean Distance": h_func = h_euclidean
        else: h_func = h_linear_conflict

    if st.button("Generate Random Puzzle", use_container_width=True):
        st.session_state.init_state = get_random_state()
        st.session_state.sol_path, st.session_state.all_visited = None, None
        st.rerun()
    speed = st.slider("Animation Speed", 0.01, 1.0, 0.1)
    limit = st.number_input("DFS Depth Limit", 100, 5000, 1000) if algo_name == "Depth-First Search" else 0

st.markdown("<h1>8-PUZZLE SOLVER</h1>", unsafe_allow_html=True)
col_left, col_mid, col_right = st.columns([1, 1.5, 1])

with col_left:
    st.subheader("States")
    st.text_input("Initial State", st.session_state.init_state, disabled=True)
    st.text_input("Goal State", GOAL_STATE, disabled=True)
    st.info(f"Strategy: {algo_name}")

with col_mid:
    st.subheader("Puzzle Board")
    board_placeholder = st.empty()
    with board_placeholder.container(): render_board(st.session_state.init_state)
    _, btn_col, _ = st.columns([0.5, 1, 0.5])
    with btn_col:
        if st.button("SOLVE PUZZLE"):
            with st.spinner("Searching..."):
                start_t = time.time()
                if algo_name == "A* Search": path, visited = solve_astar(st.session_state.init_state, h_func)
                elif algo_name == "Greedy Best-First Search": path, visited = solve_greedy(st.session_state.init_state, h_func)
                elif algo_name == "Breadth-First Search": path, visited = solve_bfs(st.session_state.init_state)
                else: path, visited = solve_dfs(st.session_state.init_state, limit)
                end_t = time.time()
                st.session_state.sol_path, st.session_state.all_visited, st.session_state.solve_time = path, visited, (end_t - start_t)
                if path:
                    for idx, step in enumerate(path):
                        with board_placeholder.container():
                            st.markdown(f"<p style='text-align:center;'>Step Transition: {idx} / {len(path)-1}</p>", unsafe_allow_html=True)
                            render_board(step)
                        time.sleep(speed)

with col_right:
    st.subheader("Performance")
    if st.session_state.all_visited:
        st.metric("Explored Nodes", len(st.session_state.all_visited))
        st.metric("Solution Steps", len(st.session_state.sol_path)-1 if st.session_state.sol_path else 0)
        st.metric("Solve Time", f"{st.session_state.solve_time:.4f}s")
    else:
        st.info("Awaiting Solve Command...")

st.divider()
t1 = st.tabs(["Exploration Logs (Visited States)"])
with t1[0]:
    st.subheader("All Visited States")
    if st.session_state.all_visited:
        st.text_area("Visited Order", " | ".join(st.session_state.all_visited), height=200)