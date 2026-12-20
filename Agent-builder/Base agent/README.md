# Base Agent

A general-purpose Python AI agent for spatial problem solving, with optional **external skill guidance**. When supplied with a skill, the same agent adopts its specialist role and methodology; without one, it acts as a general agent.

The base agent provides a model/tool loop, conversation history, local file and Python execution, web research, and optional experience memory. It does **not** bundle domain-specific skills or assume access to authenticated GIS data providers.

## Run

From the `Base agent` directory, using a Python environment with the dependencies in `requirements.txt`:

```bash
python general_agent.py
```

To use a specialist skill:

```bash
python general_agent.py --skill /path/to/SKILL.md
```

`--skill` accepts an explicit Markdown file or a directory containing `SKILL.md`. Relative paths resolve from the invoking shell's working directory. Skills are not discovered automatically.

Enable local experience memory with `--experience`:

```bash
python general_agent.py --experience
```

For programmatic integration, import `GeneralWebAgent` (also available as `SkillDrivenAgent`) from `general_agent`. For example:

```python
from general_agent import GeneralWebAgent

agent = GeneralWebAgent(
    skill_markdown="Your specialized GIS guidance...",
    skill_name="GIS Specialist",
)
answer = agent.ask("Analyze the geographic problem.")
```

Use `python general_agent.py --help` for the available options.

## Included files

| File | Purpose |
| --- | --- |
| `general_agent.py` | Main agent, prompt construction, external skill loading, tools, and CLI |
| `agent_runtime.py` | Workspace management, optional sandboxing, execution context, and recording |
| `experience_manager.py` | Optional persistence and management of agent experience |
| `keenable_search.py` | Web search integration |
| `requirements.txt` | Python dependencies |
| `test_core.py` | Offline regression tests |

The agent uses three tools: `web_search`, `execute_python`, and `view_workspace_image`. It may use a provided `Data/` folder and writes work products in `Workspace/`; those runtime directories are created or supplied as needed and are not source files.

## Configuration and safety

Set `OPENAI_API_KEY` and any required web-search credentials in the host environment or local configuration. **Do not commit credentials to GitHub.**

The runtime separates host model/search credentials from generated Python. No provider-specific access broker, bundled GIS skill catalog, or domain-data credentials are included. A skill supplies knowledge and instructions, not new service permissions. External data access must be explicitly configured and verified.

The agent supports continued conversation, a completion checkpoint, and optional experience memory. These mechanisms do not by themselves guarantee scientific correctness. Spatial analyses should still check geographic assumptions, methodological suitability, uncertainty, and outputs.

## Offline checks

From this directory:

```bash
python -m unittest test_core -v
```

The tests cover skill-file loading, specialist prompts, sanitization of credentials and broker hooks, Python execution, and runtime setup without a skill directory. They do not constitute a live model benchmark or independent validation of GIS reasoning.
