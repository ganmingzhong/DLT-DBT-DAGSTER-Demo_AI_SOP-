# Prompt Template 04: Add a Custom Python Asset in Dagster

Copy and paste this prompt to your AI assistant, replacing `<PLACEHOLDERS>`:

```text
Follow AGENTS.md. Create a new Dagster asset module `orchestration/assets/<ASSET_MODULE>.py`:
- Include the standard top-of-file header comment and section comments.
- Use `@dg.asset(group_name="gold_analytics", deps=[...], kinds={"python"})`.
- Emit `dagster/row_count` metadata in `dg.MaterializeResult`.
- Register the new asset in `orchestration/definitions.py`.
```
