# Agent Card and A2A Task Demo

A local, dependency-free teaching example for the Agent2Agent (A2A) protocol. It serves a sample Agent Card at the well-known path and accepts one JSON-RPC `SendMessage` request. The response is a completed Task containing an Artifact. The response text is deterministic so the demo works without API keys.

## Run it
1. Install Python 3.10 or newer if it is not already installed.
2. Double-click **Run A2A Agent Card Demo.bat** and leave its window open.
3. Double-click **Inspect Agent Card Fields.bat**. The browser opens the local demo.
4. Select **Send a sample message** to see the Task status and Artifact.
5. Close the server window to stop the demo.

The server listens only on `127.0.0.1` (this computer). It is not a hosted service.
