# ReportAA

AI assistant that helps craft Samsung SCSA application materials. The project bundles an
LLM-powered multi-stage agent with a Streamlit interface so applicants can analyze a
question, organize their experiences, generate an initial draft, and polish the final
answer.

## Features

- **Question analysis** – extracts competencies, tone, and constraints from the selected
  SCSA prompt.
- **Experience structuring** – summarizes free-form project notes into highlights that
  match the rubric.
- **Draft generation** – creates a human sounding response that follows the structure
  hint and length budget.
- **Review & scoring** – refines the draft and returns fit/AI-likeness scores plus
  editorial notes.

## Project layout

```
agent/
├─ graph.py          # LangGraph orchestration and node definitions
├─ prompts.py        # Prompt templates used by each node
└─ state.py          # Dataclasses describing agent artifacts
app/
└─ streamlit_app.py  # Streamlit UI wired to the agent graph
```

## Getting started

1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install streamlit langchain langchain-openai langgraph openai tiktoken
   ```
3. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY="sk-..."
   ```
4. Launch the Streamlit demo:
   ```bash
   streamlit run app/streamlit_app.py
   ```

The sidebar lets you paste an SCSA question and your experience notes. Click
“생성하기” to run the agent; the app will display the refined result, the raw draft,
structured experience snippets, and a lightweight quality report.

## Samsung SCSA prompt snapshot

| 문항 | 초점 |
| --- | --- |
| ① 지원 동기 및 입사 후 꿈 | 사용자 가치 중심의 기술 비전, 삼성 제품 경험과 연계 |
| ② 성장 과정 | 논리력, 공동체 경험, 꾸준함을 보여주는 서사 |
| ③ 사회 이슈 견해 | AI의 기회와 위험을 균형 있게 다루는 책임감 |
| ④ 직무 전문성 | LangChain·Vertex AI 등 실무 역량과 개선 아이디어 |

## License

MIT License. See [LICENSE](LICENSE) for details.
