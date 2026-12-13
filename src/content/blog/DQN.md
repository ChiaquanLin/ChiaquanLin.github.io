---
title: 强化学习之入门笔记《Hand on Modern RL》（六）
description: 奖励函数设计
pubDate: 2026-11-25
tags: [DQN]
categories: [技术]
draft: false
---


## 一、 核心问题：什么是“致命三要素”（Deadly Triad）？

在强化学习中，当以下三个要素**同时出现**时，价值函数（如 $Q$ 值）的训练极易出现剧烈震荡甚至发散：

1. **函数逼近（Function Approximation）**：用神经网络等参数化模型代替表格来估计 $Q$ 值，所有状态和动作共享同一组参数 $\theta$。
2. **自举（Bootstrapping）**：不用等到整局结束拿到真实累计回报，而是用**当前（或滞后）网络对下一步状态的估计值**来构造更新目标。
3. **离线策略学习（Off-policy Learning）**：计算目标时采用最优动作最大化（如 Q-learning 中的 $\max_{a'} Q(s', a')$），与实际执行动作的行为策略不一致。

### 为什么 Q-Table 相对稳定，而神经网络容易震荡？

* **Q-Table（表格型）**：每个 $(s, a)$ 对应一个独立格子。更新 $Q(s, a)$ 时只改当前格子，一般不会顺手改掉 $s'$ 对应格子的值，因此在适当条件下具备收敛保证。
* **神经网络（函数逼近）**：参数 $\theta$ 全局共享。更新 $\theta$ 以拉近 $Q_\theta(s, a)$ 时，会连带改变网络对其他状态（包括 $s'$）的输出映射；下一轮再算 $s'$ 的最大值时，目标值（TD Target）可能发生大幅跳变，甚至因 $\arg\max$ 选出的动作切换而出现断崖变化。

---

## 二、 完整训练循环的先后顺序（以神经网络为例）

给定一条转移经验 $(s, a, r, s')$、学习率 $\alpha$（或 $\eta$）、折扣因子 $\gamma$，在**无 Target Network 的基础神经网络 Q-learning** 中，一次单步更新的严格顺序如下：

### 第 1 步：前向传播 + 计算 TD Target 与 TD Error（只读不改）

* **参数状态**：参数仍为更新前的 $\theta_{\text{旧}}$，**尚未发生参数修改**。
* **计算过程**：
1. 用 $\theta_{\text{旧}}$ 前向计算当前预测值 $Q_{\theta_{\text{旧}}}(s, a)$。
2. 用 $\theta_{\text{旧}}$ 前向计算下一步状态的最大价值 $\max_{a'} Q_{\theta_{\text{旧}}}(s', a')$。
3. 确定本步的临时监督目标与误差：

$$\text{TD Target} = r + \gamma \max_{a'} Q_{\theta_{\text{旧}}}(s', a')$$


$$\text{TD Error} = \text{TD Target} - Q_{\theta_{\text{旧}}}(s, a)$$





### 第 2 步：损失求导 + 反向传播 + 梯度下降（真正更新参数 $\theta$ 的唯一一步）

* **参数状态**：**在此步正式更新**，参数从 $\theta_{\text{旧}}$ 变为 $\theta_{\text{新}}$。
* **计算过程**：
1. 定义均方误差损失函数（将本步的 $\text{TD Target}$ 视为常数）：

$$\mathcal{L}(\theta) = \frac{1}{2}\big(\text{TD Target} - Q_\theta(s, a)\big)^2$$


2. 对 $\mathcal{L}(\theta)$ 求导，并通过反向传播（链式法则）算出每个参数 $\theta$ 对当前损失的梯度：

$$\frac{\partial \mathcal{L}}{\partial \theta} = -\text{TD Error} \cdot \nabla_\theta Q_{\theta_{\text{旧}}}(s, a)$$


3. 按**梯度下降**规则反着梯度方向迈步，更新参数：

$$\theta_{\text{新}} \leftarrow \theta_{\text{旧}} - \alpha \frac{\partial \mathcal{L}}{\partial \theta} = \theta_{\text{旧}} + \alpha \cdot \text{TD Error} \cdot \nabla_\theta Q_{\theta_{\text{旧}}}(s, a)$$




* **副作用埋下**：因为所有输入共享参数 $\theta$，参数变成 $\theta_{\text{新}}$ 后，网络对 $s'$ 的输出映射可能已经被顺带改变（例如原本 $\max Q(s', \cdot) = 8.0$，在 $\theta_{\text{新}}$ 下可能变成 $4.0$）。

### 第 3 步：进入下一轮，用新参数重新前向计算（不是“二次更新”，而是“重新查账”）

* **参数状态**：下一轮迭代开始时，手头的网络已经是 $\theta_{\text{新}}$。
* **计算过程**：用 $\theta_{\text{新}}$ 重新前向计算 $s'$ 的价值，此时才**观测到**第 2 步改参数留下的影响，从而算得新的目标值（如 $1.0 + 0.99 \times 4.0 = 4.96$），随后再进入新一轮“算误差 → 反向传播与梯度下降改参数”的循环。

---

## 三、 基础知识串讲：损失函数、反向传播、梯度下降

1. **最小化损失函数**：损失函数 $\mathcal{L}(\theta)$ 度量预测值与目标值的差距；最小化损失，就是寻找使 $\mathcal{L}(\theta)$ 尽可能小的参数组合 $\theta$。
2. **梯度下降**：梯度 $\nabla_\theta \mathcal{L}$ 指向损失上升最快的方向；要减小损失，需沿负梯度方向更新参数 $\theta \leftarrow \theta - \alpha \nabla_\theta \mathcal{L}$。学习率 $\alpha$ 决定步长，过小收敛慢，过大易跨过最优解导致震荡或发散。
3. **反向传播**：基于微积分链式法则，在前向传播算出预测与 Loss 后，从输出端向输入端逐层回传导数，高效求出深层与浅层各个参数对应的梯度，供优化器更新参数。

---

## 四、 破局机制：Target Network 与 Replay Buffer

### 1. Target Network（目标网络，如 DQN）

* **为什么会出现“用旧参数算下一步”的机制？**
在无 Target Network 的朴素方法中，第 1 步用 $\theta_{\text{旧}}$ 算目标只是因为参数还没改，而**第 2 步改完得到 $\theta_{\text{新}}$ 后，第 3 步/下一轮其实是直接用新网络 $\theta_{\text{新}}$ 算目标的**——正因为每步都立刻用最新网络算目标，靶子才会一步一跳。
引入 Target Network 后，维护**主网络 $\theta$**（每步更新，算当前预测）和**目标网络 $\theta^-$**（每隔 $C$ 步才从主网络复制一次参数，算下一步目标）。
* **关键细节**：
* **同步的是网络参数（权重），不是状态**；状态来自环境交互，不会被同步操作抹除或替换。
* 在同步间隔的 $C$ 步内，目标网络参数冻结，使 TD Target 的计算尺度保持相对稳定，给主网络留出稳定的收敛空间。



### 2. Replay Buffer（经验回放池）与 Batch 更新

* 实际训练中，每一步更新往往**不是只用单个状态/单条转移**，而是把 $(s_t, a_t, r_t, s_{t+1})$ 存入经验回放池，每次更新随机抽取一个 **Mini-batch**（如 32 或 64 条）一起算平均 Loss 并更新主网络参数，以打破连续样本的时间相关性、平滑梯度。

---

## 五、 概念辨析：为什么这仍然是 TD，而不是蒙特卡洛（MC）？

即使引入了 **Target Network** 和 **Replay Buffer（抽历史 batch）**，它依然属于**时序差分（TD）**，而非**蒙特卡洛（MC）**：

| 对比维度 | 时序差分 / DQN（含 Target Net 与 Replay Buffer） | 蒙特卡洛方法（MC） |
| --- | --- | --- |
| **更新时机** | 拿到单步转移即可更新，**无需等待回合结束** | **必须等整个回合终止**，拿到全程真实累计回报 $G_t$ 后再更新 |
| **目标值构成** | 眼前奖励 $r$ + **对下一步价值的估计** $\gamma \max_{a'} Q_{\theta^-}(s', a')$ | 从时刻 $t$ 到回合结束所有**实际发生的折扣奖励总和** $G_t$ |
| **是否自举** | **是**（依赖价值估计） | **否**（依赖真实完整回报采样） |
| **Replay Buffer 的作用** | 存储并打乱抽取**单步转移片段**做批量梯度更新，不改变单步自举性质 | MC 关注完整轨迹回报的平均，与单步 TD 目标构造机制不同 |

---



**Algorithm: Deep Q-Network (DQN)**

1. 初始化 Q 网络参数 $\theta$，目标网络 $\theta^- \leftarrow \theta$，回放池 $\mathcal{D}$
2. **for** $\text{episode} = 1, 2, \dots$ **do**
3.  获取初始状态 $s$
4.  **for** $t = 1, 2, \dots$ **do**
5.   $a \leftarrow \varepsilon\text{-greedy}(Q(s, \cdot; \theta))$
6.   执行 $a$，观察 $r, s', d$
7.   $\mathcal{D}.\text{push}(s, a, r, s', d)$
8.   从 $\mathcal{D}$ 采样 batch $\{(s_i, a_i, r_i, s'_i, d_i)\}_{i=1}^B$
9.   $y_i \leftarrow r_i + \gamma(1 - d_i)\max_{a'} Q(s'_i, a'; \theta^-)$
10.   $\mathcal{L}(\theta) \leftarrow \frac{1}{B}\sum_{i=1}^B (y_i - Q(s_i, a_i; \theta))^2$
11.   $\theta \leftarrow \theta - \alpha\nabla_\theta \mathcal{L}$
12.   每隔 $C$ 步：$\theta^- \leftarrow \theta$
13.   $s \leftarrow s'$
14.  **end for**
15. **end for**

其中 $\varepsilon\text{-greedy}$ 表示以 $\varepsilon$ 概率随机探索，$1 - \varepsilon$ 概率选 $a = \arg\max_{a'} Q(s, a'; \theta)$。

![dqn](../../images/dqn.svg)