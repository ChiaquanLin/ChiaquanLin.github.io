import gymnasium as gym
import ale_py
from stable_baselines3 import DQN
from stable_baselines3.common.env_util import make_atari_env
from stable_baselines3.common.vec_env import VecFrameStack, VecTransposeImage
from stable_baselines3.common.callbacks import BaseCallback, CallbackList, CheckpointCallback, EvalCallback
import csv
import numpy as np
from typing import Any
from pathlib import Path


gym.register_envs(ale_py)

class EvaluationCsvCallback(EvalCallback):
    def __init__(self, *args: Any, csv_path: Path, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.csv_path = csv_path
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        with self.csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timesteps", "mean_reward", "std_reward", "mean_ep_length", "std_ep_length"])

    def _on_step(self) -> bool:
        continue_training = super()._on_step()
        if self.eval_freq > 0 and self.n_calls % self.eval_freq == 0 and self.evaluations_results:
            rewards = np.array(self.evaluations_results[-1], dtype=float)
            lengths = np.array(self.evaluations_length[-1], dtype=float)
            with self.csv_path.open("a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    self.num_timesteps,
                    float(rewards.mean()),
                    float(rewards.std()),
                    float(lengths.mean()),
                    float(lengths.std()),
                ])
        return continue_training

if __name__ == "__main__":
    N_ENVS = 1
    SEED   = 43
    MONITOR_DIR = "./tests/pong/"

    # 训练环境
    wrapper_kwargs = {
        "noop_max": 30,
        "frame_skip": 4,
        "screen_size": 84,
        "terminal_on_life_loss": False,
        "clip_reward": False,
        "action_repeat_probability": 0.0,
    }

    env_kwargs = {
        "frameskip": 1,
        "repeat_action_probability": 0.0,
    }
    
    train_env = make_atari_env(
        "ALE/Pong-v5",
        n_envs=N_ENVS,
        seed=SEED,
        monitor_dir=MONITOR_DIR+"train/",
        wrapper_kwargs=wrapper_kwargs,
        env_kwargs=env_kwargs
    )
    train_env_vec = VecFrameStack(train_env, n_stack=4)

    eval_env = make_atari_env(
        "ALE/Pong-v5",
        n_envs=N_ENVS,
        seed=SEED,
        monitor_dir=MONITOR_DIR+"val/",
        wrapper_kwargs=wrapper_kwargs,
        env_kwargs=env_kwargs
    )
    eval_env_vec = VecFrameStack(eval_env, n_stack=4)

    callbacks = [
        EvaluationCsvCallback(
            eval_env_vec,
            best_model_save_path=MONITOR_DIR,
            log_path=MONITOR_DIR+"val/",
            eval_freq=max(50_000 // 1, 1),
            n_eval_episodes=5,
            deterministic=True,
            render=False,
            csv_path=Path(MONITOR_DIR + "val/eval_metrics.csv"),
        ),
        CheckpointCallback(
            save_freq=max(250_000 // 1, 1),
            save_path=MONITOR_DIR+"checkpoints",
            name_prefix="dqn_atari",
        ),
    ]

    model = DQN(
        "CnnPolicy",
        VecTransposeImage(train_env_vec),
        learning_rate=1e-4,
        buffer_size=100_000,
        learning_starts=100_000,
        batch_size=32,
        tau=1.0,
        gamma=0.99,
        train_freq=4,
        gradient_steps=1,
        target_update_interval=1_000,
        exploration_fraction=0.10,
        exploration_initial_eps=1.0,
        exploration_final_eps=0.01,
        max_grad_norm=10,
        optimize_memory_usage=False,
        replay_buffer_kwargs=None,
        tensorboard_log=MONITOR_DIR,
        verbose=1,
        seed=SEED,
        device="auto"
    )

    model.learn(
        total_timesteps=1_000_000,
        callback=CallbackList(callbacks),
        tb_log_name="DQN-LOG",
        progress_bar=True,
    )


    final_model_path = Path(MONITOR_DIR) / "final_model"
    model.save(str(final_model_path))

    train_env.close()
    eval_env.close()