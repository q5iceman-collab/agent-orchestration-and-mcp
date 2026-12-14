# Task and Artifact Example

A **Task** tracks work: its `id`, `contextId`, `status`, and optional output. An **Artifact** is one output produced by the task. The sample server sends a message, returns a completed task, and includes a text artifact named `course-note.txt`.

```json
{
  "result": {
    "task": {
      "id": "task-id",
      "contextId": "conversation-context-id",
      "status": { "state": "TASK_STATE_COMPLETED" },
      "artifacts": [{
        "artifactId": "artifact-id",
        "name": "course-note.txt",
        "parts": [{ "text": "The completed output." }]
      }]
    }
  }
}
```

The identifiers above are illustrative. The demo generates fresh ids each run.
