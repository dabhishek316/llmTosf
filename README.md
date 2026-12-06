# Prompt to AI Factory: 6 stages of AI engineering

One Jupyter notebook that builds the same refund-support assistant six times. The model stays the same
(Claude, through the Anthropic Python SDK). Each stage adds one more layer of engineering around it.

| Stage | You design | Who decides the next step |
|---|---|---|
| 1. Prompt | One sentence | You |
| 2. Context | Everything the model sees | You |
| 3. Harness | Tools, guardrails, limits | The model, inside your fence |
| 4. Loop | A cycle with a check and a stop | The check |
| 5. Graph | Several workers and the routes between them | The graph |
| 6. Factory | A line from incoming work to approved output | The pipeline, plus one human gate |

## Run it

```
pip install anthropic jupyter
jupyter notebook simple_prompt.ipynb
```

The setup cell asks for your Anthropic key and keeps it only in the running session.

## Files

- `simple_prompt.ipynb` - the notebook, with a diagram for every stage
- `stage1_prompt.png` ... `stage6_factory.png` - the stage diagrams
- `make_stage_diagrams.py` - the script that draws the diagrams
