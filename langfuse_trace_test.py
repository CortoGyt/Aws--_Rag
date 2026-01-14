from config import langfuse

root = langfuse.start_span(name="root_test", input="test question")
child = root.start_span(name="guardrail_output", input={"q":"test"})
child.update(output={"status":"started"})
child.end()
root.end()
langfuse.flush()