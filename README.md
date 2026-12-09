# Fall Case Review Assistant, version 4 (home use)

This is the fourth version of my DESIGNTK 530 final project. The search over 57,209 NEISS 2024 older-adult fall notes, the nine-step agent, the two machine learning models, and the benchmark are the same as in version 1. What changed is who the app is for and how a person moves through it.

Version 1 and the full write-up (benchmark results and the portfolio) are in the main repository: **[link to main repo]**.

## Who it is for now
I narrowed the app to **people at home**: a family member or caregiver, or an older adult who fell. At Demo Day, reviewers pointed out that facility staff already know the checks, and that families who have less clinical background are the ones who gain most from seeing real cases and a checklist. I took the facility option out of the interface. The code for it is still in `agent.py`, so the pipeline the benchmark tested is unchanged. Facility staff, and families whose relative fell inside a facility ("questions to ask the care team"), are listed as next steps.

## What changed after feedback
| Feedback | What I did |
|---|---|
| Program director: think about what the user walks away with | Every search ends with a **one-page review brief**. It has the user's own words, when the fall happened, what the similar cases show, the items they ticked, their notes, past outcomes, and the cases used. It downloads as an HTML page or as text. |
| Program director: use the fall prevention handout | A **Make home safer** checklist paraphrases the CDC home fall prevention checklist (STEADI) and puts first the sections the matched cases mention most. |
| Program director: use K-Means for "high-risk" | Story groups say whether their past admission rate is **higher than, lower than, or close to** the average. I did not call them high risk, because the groups come from wording and only loosely track admission. |
| Demo Day: narrow the audience | Two roles instead of three (see above). |
| Demo Day: the app should not be used right after a fall | The first question is **when the fall happened**. For a fall in the last few hours, or if the person is not sure, the app asks whether everyone is okay. If someone is hurt it shows a full-screen "Get help now" card with a Call 911 link and nothing else. If everyone is okay it lists signs that can show up hours later. The red-flag word check still runs on whatever the user types. |
| Demo Day: let people choose prevention or cases first | After the description the user picks **Make home safer** or **See similar cases**. Whichever comes first, the other is next, and both end in the brief. |
| Demo Day: make it easier to take in, and think about hurried or anxious users | Results are now three icon cards ("3 of 5 happened at night"), then one case at a time with Previous and Next. The original note, the story-group comparison, and the step-by-step trace sit behind taps. The urgent notice and the recency check come before any reading. |

The agent, the prompts, and the models did not change, so the benchmark results in the main repository still describe the search and the safety checks. The new screens are code only, with no extra AI calls.

## Run it
```
pip install -r requirements.txt
# add your key to .streamlit/secrets.toml (never commit this file):  OPENAI_API_KEY = "..."   (optional: OPENAI_MODEL = "...")
streamlit run app.py
python -m pytest tests          # 28 tests, with a fake AI client, no key needed
```
The theme file must be at `.streamlit/config.toml` (inside the `.streamlit` folder) so the app stays in its light theme. On Streamlit Cloud, put `OPENAI_API_KEY` under the app's Secrets. Each app has its own secrets.

## Files
| File | What is in it |
|---|---|
| `app.py` | The Streamlit screens and styling |
| `agent.py` | Text cleaning, the OpenAI wrapper, keyword search, the admission model, the red-flag rules, and the nine-step agent |
| `brief.py` | The home checklist, the story-group comparison, and the review brief |
| `build_ml.py` | Rebuilds the story groups and the admission evaluation from the NEISS file |
| `data/` | The notes with their story groups, and the model metrics |
| `benchmark/` | The 37 cases, the script, and the results from the main repository |
| `docs/agent_workflow.png` | The workflow figure on the How it works screen |
| `tests/` | Tests for the agent and the brief |

## Limits
- The checklist is general fall-prevention guidance, not medical advice and not a home assessment. A different handout from an emergency room may list other items.
- The recency check and the "Get help now" and "keep an eye on them" wording paraphrase public CDC and National Institute on Aging guidance. I wrote the short lists myself, and they are not a clinical screen.
- The red-flag word list is English only, and I wrote it myself.
- The benchmark was run before the audience change and the new screens. It covers the search, the summaries, and the safety checks, not the new flow. I have not run a usability test of the new flow with people yet.
- I could only test the new screens with stand-ins and then by hand in the deployed app, so they may look different on other Streamlit versions.

Claude helped me write this code. I read it, ran the tests, and went through each screen myself.
