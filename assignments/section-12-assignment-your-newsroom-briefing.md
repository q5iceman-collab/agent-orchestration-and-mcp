# Assignment: Your Newsroom Briefing
Section 12: Capstone: The AI Research Newsroom

## Goal
Run your newsroom on a topic of your choice and show the briefing, the trace and the eval score.

## Steps
1. Start Jaeger and the A2A fact-checker as shown in the guide.
2. Run the newsroom with your own topic on the command line.
3. Open the run in Jaeger and check the order, the slowest steps and any red error spans.
4. Open the published Markdown briefing and the eval line.

## What to submit
The briefing (Markdown), a trace screenshot and the eval score.

## Model answer
Model briefing (shape):
```
# How do honeybees choose a new home?
Scout bees search for cavities and report back with a waggle dance [1]. ...
## Sources
[1] Swarming (honey bee), Wikipedia, https://en.wikipedia.org/wiki/Swarming_(honey_bee)
[2] ... arXiv ...
```
Trace: editor plan, two researcher spans side by side, writer, then fact-check rounds over A2A with source fetches inside. Eval: code checks 5/5 (every claim cited, every citation has a link), judge questions scored out of 6.

## Common mistakes
- A briefing with no citations or citations without source links.
- A fact-checker that was never wired, so the review spans are missing.
- A missing trace screenshot or a trace that does not include the fact-checker.
- Hitting the step budget and submitting a partial run; rerun it.

Share your work and questions in the course Q&A.