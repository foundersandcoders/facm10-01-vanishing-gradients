# K2 Generator: software factory

Founders and Coders project of team Vanishing Gradients (Youness Sebbari, Ibrahim Daher, AMO Consultancy). Set up on 02/12/2026.

## Connect

One-time: your public SSH key is saved at the bottom of learn.foundersandcoders.com/machines. Add this to `~/.ssh/config` on your laptop:

```
Host vanishing-gradients
  HostName 172.30.0.35
  Port 2222
  User dev
  ProxyJump teams@2.29.158.221
```

Then `ssh vanishing-gradients` and `cd /workspace`. Or `ssh teams@2.29.158.221` and pick Vanishing Gradients. VS Code: Remote-SSH, host `vanishing-gradients`, folder `/workspace`.

Agents: `claude agents`. Start each agent's name with your own, for example `youness-t1-solution`.

## Run the factory

```
cd /workspace
FACTORY_AUTHOR=<your-github-username> factory/loop.sh 3 2   # 3 builder runs, 2 USD max each
# Works in .claude/worktrees/factory-run on branch factory-run, never on main.
# Each commit is authored by you. At the end the branch is pushed and a pull request opened for your teammate.
git log --oneline        # what was built
cat PLAN.md              # what is left
```

## Build and test the C# code

```
cd /workspace
dotnet test              # uses K2Generator.sln at the repository root
```

## Run the model evaluation

```
cd /workspace/model
python3 run_baseline.py --model <name> --base-url <OpenAI-compatible endpoint> --split examples
K2GEN_CASES=/home/dev/k2-holdout/cases.jsonl python3 run_baseline.py --model <name> --split heldout
python3 score.py
```

The 10 held-out applications are in `/home/dev/k2-holdout`, outside the repository. Builder agents are denied access to that folder in `.claude/settings.json`.

## Where things stand

- Visible scenarios: 20. Held-out: 10. All synthetic.
- First model baseline (11/11/2026): qwen2.5:3b, 30% fully correct, field F1 0.85, schema valid 100%.
- Next tasks: `PLAN.md`, starting with the C# validation layer (T1 to T7).
- The compiler line needs a Windows build K2 server. Tasks K1 to K3 run at AMO.
