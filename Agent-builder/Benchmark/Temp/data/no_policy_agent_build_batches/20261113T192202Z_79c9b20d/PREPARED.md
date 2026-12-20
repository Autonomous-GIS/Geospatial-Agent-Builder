# Prepared no-policy agent batch

Status: **prepared only; no agents built and no API calls made**.

Ten exact requests from the original published builds; three workers; 100 construction steps per agent; `gpt-6-luna` with **medium reasoning effort**. The no-policy builder receives no empirical policy catalog, curated GIScience guidance, prior skills, benchmark questions or datasets.

| Agent | Exact construction request |
| --- | --- |
| Cartography | Build a GIS agent specializing in Cartography. |
| GIS Data Management | Build a GIS agent specializing in GIS Data Management. |
| Spatial Analysis | Build a GIS agent specializing in Spatial Analysis. |
| Spatial Modeling | Build a GIS agent specializing in Spatial Modeling. |
| Web GIS | Build a GIS agent specializing in Web GIS. |
| Urban Planning | Build a GIS agent specializing in Urban Planning. |
| Hydrology | Build a GIS agent specializing in Hydrology. |
| Environmental Science | Build a GIS agent specializing in Environmental Science. |
| Public Health | Build a GIS agent specializing in Public Health. |
| Disaster Management | Build a GIS agent specializing in Disaster Management. |

[Machine-readable build plan](build_plan.json) · [Source lock](source_lock.json) · [Preparation checks and comparison with original requests](preparation_verification.json)

Launch from the repository root (creates a fresh run directory):

```bash
PYTHONDONTWRITEBYTECODE=1 /bigdata/s0/abk6234/conda_envs/gis_skill_builder/bin/python -u 'Agent-builder/Agent Builder - No-Policy/build_agents.py' --workers 3
```

This medium-reasoning plan supersedes the earlier high-reasoning preparation. No builds have started.
