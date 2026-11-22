
GRID_SIZE = 4
START = (0, 0)
GOAL  = (3, 3)
TRAP  = (1, 1)
TERMINALS = [TRAP, GOAL]

ACTIONS = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}

GOAL_REWARD = 1.0
TRAP_REWARD = -1.0
STEP_REWARD = -0.01

GAMMA = 0.95

def transition(state, action):
    if state in TERMINALS:
        return state, 0.0, True

    a_r, a_c = ACTIONS[action]
    next_state = (state[0]+a_r, state[1]+a_c)

    if not (0 <= next_state[0] < GRID_SIZE and 0<= next_state[1] < GRID_SIZE):
        next_state = state

    if next_state == GOAL:
        return next_state, GOAL_REWARD, True
    if next_state == TRAP:
        return next_state, TRAP_REWARD, True

    return next_state, STEP_REWARD, False


def value_iteration():
    # 动态规划
    states = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)]
    values = {state: 0.0 for state in states}

    for _ in range(100):
        updated = values.copy()
        for state in states:
            if state in TERMINALS:
                continue

            best_value = float("-inf")

            for action in ACTIONS.keys():
                next_state, reward, done = transition(state, action)
                val = reward if done else reward + GAMMA * values[next_state]
                if val > best_value:
                    best_value = val
            updated[state] = best_value

        values = updated
    return values

def q_learning():
    import random

    q_value = []
    for _ in range(GRID_SIZE):
        q_r = []
        for _ in range(GRID_SIZE):
            action_dict = {}
            for key in ACTIONS.keys():
                action_dict[key] = 0.0
            q_r.append(action_dict)
        q_value.append(q_r)
    
    # q_value = [[[0.0 for _ in range(len(ACTIONS.keys()))] for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]

    learning_rate = 0.15
    epsilon = 0.2
    episodes = 300
    for episode in range(episodes):
        state = START

        for _ in range(100):
            # 行为策略
            if random.random() < epsilon:
                keys = list(ACTIONS.keys())
                action = random.choice(keys)
            else:
                row = q_value[state[0]][state[1]]
                max_q = max(row.values())

                best_actions = []
                for k, v in row.items():
                    if abs(v-max_q) < 1e-9:
                        best_actions.append(k)

                action = random.choice(best_actions)

            next_state, reward, done = transition(state, action)

            # 目标策略
            next_max_q = 0.0 if done else max(q_value[next_state[0]][next_state[1]].values())

            old_q = q_value[state[0]][state[1]][action]
            td_target = reward + GAMMA * next_max_q
            q_value[state[0]][state[1]][action] = old_q + learning_rate * (td_target - old_q)

            state = next_state
            if done:
                break

    return q_value

if __name__ == "__main__":
    print("1. 正在运行价值迭代（计算上帝视角理论最优值 V*）...")
    optimal_values = value_iteration()
    print(f"起点 (0,0) 的理论最优价值 V*(0,0) = {optimal_values[START]:.4f}\n")

    print("2. 正在通过 Q-Learning 进行试错训练...")
    trained_q = q_learning()
    
    print("3. 训练完成！测试智能体学到的走法：")
    state = START
    path = [state]
    total_reward = 0.0
    
    for _ in range(20):
        # 纯贪婪测试（不探索，只走 Q 值最高的路）
        row = trained_q[state[0]][state[1]]
        action = max(row, key=row.get)
        next_state, reward, done = transition(state, action)
        total_reward += reward
        state = next_state
        path.append(state)
        if done:
            break
            
    print(f"智能体实际行走路径: {path}")
    print(f"是否成功到达终点: {'成功到达 G！' if path[-1] == GOAL else '失败'}")
    print(f"总获得奖励: {total_reward:.2f}")