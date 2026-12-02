# Fall Case Review Assistant, version 3 (screen-by-screen interface)

This is the third version of my DESIGNTK 530 final project. It keeps everything from version 1 (the search over 57,209 NEISS 2024 older-adult fall notes, the nine-step agent, the two machine learning models, and the benchmark). Version 2 added what the user walks away with. This version also rebuilds the interface as one screen at a time, following my wireframes.

Version 1 and the full write-up (sections 1 to 6, benchmark results, and the portfolio) are in the main repository: **[link to main repo]**.

## What changed after my program director's feedback
| Feedback | What I did |
|---|---|
| Think about what the user walks away with | Every search now ends with a **one-page review brief**: the user's own words, what the similar cases show, the items they ticked, their notes, past outcomes, and the cases used. It downloads as an HTML page (print it to save a PDF) or as text, and it can be saved to Saved reviews. |
| Use the fall prevention handout | Family and older-adult users get a **Make it safer at home** checklist. The items paraphrase the CDC's home fall prevention checklist (STEADI) and are ordered by what the matched cases mention. Facility staff get a bedside checklist built from the agent's own questions. |
| Use K-Means for high-risk scenarios | The story groups now say whether their past admission rate is **higher, lower, or close to average**. I did not call them "high risk": the groups come from wording, and their link to admission is weak (AUC 0.61), so they describe past visits, not a person's risk. |
| Show the factors | A **Factors in these cases** card counts the tags across the matched cases. |
| Wireframes (phone-style, one step at a time) | The app is now a **flow of screens**: pick who is using it, describe the fall, read similar cases, explore further (checklist), and get the review brief, with a progress bar and Back buttons. A **bottom bar** (Check, Home, Saved, More) switches between the main areas; How it works, Evaluation, and Data and models are under More. The flow sits in a phone-width card, centered on a desktop. If the description has red-flag words (such as a head strike or a blood thinner), an **urgent-notice popup** with a Call 911 link opens first. |

The agent, the prompts, and the models are unchanged in every version, so the benchmark results in the main repository still describe this version. All the new pieces are code only: no extra AI calls.

## Run it
```
pip install -r requirements.txt
# add your key to .streamlit/secrets.toml (never commit this file):  OPENAI_API_KEY = "..."   (optional: OPENAI_MODEL = "...")
streamlit run app.py
python tests/test_agent.py     # 16 tests with a fake AI client
python tests/test_brief.py     # 9 tests for the checklist and brief
```
On Streamlit Cloud, put `OPENAI_API_KEY` (and `OPENAI_MODEL` if you use one) under the app's Secrets. Each app has its own secrets, so add them to this app too.

## Files
| File | What is in it |
|---|---|
| `app.py` | The Streamlit interface: the screens, the bottom bar, and the styling |
| `agent.py` | Text cleaning, the OpenAI wrapper, keyword search, the admission model, and the nine-step agent (same as version 1) |
| `brief.py` | The home-safety checklist, the story-group comparison, and the review brief (new) |
| `build_ml.py` | Rebuilds the story groups and admission evaluation from the NEISS file |
| `data/` | The notes with their story groups, and the model metrics |
| `benchmark/` | The 37 cases, the script, and the results from the main repository, used by the Evaluation screen |
| `docs/agent_workflow.png` | The workflow figure shown on the How it works screen |
| `tests/` | Tests for the agent and the brief |

## Limits
The checklist is general fall-prevention guidance, not medical advice and not a home assessment. It has not been red-teamed like the AI summaries were. The bottom bar, popup, and phone-width card use Streamlit features that I could only test with stand-ins, so they may look different on different Streamlit versions. The CDC checklist is paraphrased, and a different handout from an emergency room may list other items. Claude helped me write this code; I read and tested it as described in the main repository.
