import random

STATES = ["S", "M", "G"]

GAMMA = 1.0 # 折扣因子


def step(state, action):
    if state == "S":
        return ("M", -1) if action == "right" else ("S", -2)
    if state == "M":
        return ("G", -1) if action == "right" else ("S", -2)
    return "G", 0

def sample_action():
    return "right" if random.random() < 0.8 else "left"


def pd(n_iter=1000000):
    V = {"S": 0.0, "M": 0.0, "G": 0.0}

    for _ in range(n_iter):
        old = V.copy()

        V["S"] = 0.8 * (-1 + GAMMA * old["M"]) + 0.2 * (-2 + GAMMA * old["S"])
        V["M"] = 0.8 * (-1 + GAMMA * old["G"]) + 0.2 * (-2 + GAMMA * old["S"]) 
        V["G"] = 0

    return V

def mc(n_iter=10000):
    random.seed(0)
    V = {"S": 0.0, "M": 0.0, "G": 0.0}


    for _ in range(n_iter):
        # 模拟一整局

        current_state = "S"

        record = []

        while current_state != "G":
            action = sample_action()
            next_state, reward = step(current_state, action)
            record.append([current_state, reward, next_state])

            current_state = next_state

        for i in range(0, len(record), 1):
            G_t = 0

            for m in record[i:]:
                G_t = G_t + m[1]

            new = record[i]

            record[i] = new+[G_t]

        for idx, i in enumerate(record):
            old_V = V.copy()
            V[i[0]] = old_V[i[0]] + 1/(idx+1) * (i[3] - old_V[i[0]])


    return V
        

def td(n_iter=1000):
    random.seed(0)
    V = {"S": 0.0, "M": 0.0, "G": 0.0}
    N = {"S": 0.0, "M": 0.0, "G": 0.0}      # 随着迭代次数的增加，学习率相应减少

    for _ in range(n_iter):
        state = "S"
        while state != "G":
            action = sample_action()

            next_state, reward = step(state, action)

            N[state] += 1
            alpha = 1.0 / N[state]

            target = reward + GAMMA * V[next_state]
            V[state] += alpha * (target - V[state])
            state = next_state

    return V






if __name__ == "__main__":
    print(pd())
    print(mc())
    print(td())