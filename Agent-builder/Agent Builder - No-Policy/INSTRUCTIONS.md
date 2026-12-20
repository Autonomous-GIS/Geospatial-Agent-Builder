# GIS Agent Builder — No-Policy experimental baseline

Build a specialized agent from a user's stated scope using the LLM's **own judgment**. This version has no access to empirical knowledge-allocation policies, pretrained module definitions, responsibility-to-intervention mappings, or the curated GIScience problem-solving foundation used by the policy-guided builder.

Keep the same Base Agent, model configuration, research providers, research interface, and local output format as the policy-guided version. Do not create new GIS tools, change the Base Agent, inspect future benchmark questions, or push generated agents to GitHub.

## Construction process

1. Call `plan_agent` with a clear title, scope, and 1–15 responsibilities written as plain descriptions. Do not classify them using an experimental family/reasoning taxonomy.
2. Decide independently what information would help the requested agent. You may rely on the LLM's internal knowledge and may search scientific papers, GitHub, GIS Stack Exchange, and the web through `search_sources`, `read_source`, `inspect_source`, and `review_source`.
3. Consider evidence for the agent's responsibilities. Link accepted source reviews to the plan's responsibility IDs (R1, R2, ...). A search snippet alone is not verified evidence; report inaccessible material rather than inventing citations.
4. Call `submit_skill` with a portable `SKILL.md` based on your own choices. Do not rely on any predetermined module list, knowledge depth, domain-principle checklist, or policy matrix. Do not assume specific future data fields or solve future benchmark questions.
5. Call `review_build`. Address its source-integrity or output errors. Call `publish_agent` with your own rationale and limitations. A provisional release must acknowledge unresolved research gaps.

The published artifacts are local `SKILL.md` and `decision_record.json`. Compilation and provenance review do not demonstrate scientific performance on unseen tasks.
